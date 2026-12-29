"""Verified temporary Linux backport installation/receipt for technical CI.

The local build is not a public release. The same source-built artifact must
survive dependency resolution, actual import, RECORD verification and native
regression. Container verification trusts only the transferred artifact and
receipt from a native builder stage in the same Dockerfile, not arbitrary
external attestation files. Normal CI independently rebuilds before verifying.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import platform
import subprocess
import sys
from importlib.metadata import distributions
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import url2pathname

# Isolated invocation deliberately uses the exact trusted sibling helper rather
# than an arbitrary module with this name on PYTHONPATH.
spec = importlib.util.spec_from_file_location(
    "mhrn_native_pillow_calibration", Path(__file__).with_name("calibrate.py")
)
if spec is None or spec.loader is None:
    raise RuntimeError("missing trusted backport builder")
calibration = importlib.util.module_from_spec(spec)
spec.loader.exec_module(calibration)


def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def linux_platform():
    require(sys.flags.isolated == 1, "run under python -I to avoid import shadowing")
    require(
        sys.platform == "linux",
        "Linux technical CI helper only; no unsupported-platform fallback",
    )
    return calibration.native_platform()


def verified_artifact(output: Path, independent: bool = False):
    tag, suffix, glibc = linux_platform()
    name = f"pillow-{calibration.LOCAL}-{tag}-{tag}-linux_x86_64.whl"
    wheel = output / name
    receipt_path = output / "build-receipt.json"
    require(
        wheel.is_file()
        and not wheel.is_symlink()
        and receipt_path.is_file()
        and not receipt_path.is_symlink(),
        "missing exact native-built backport wheel or receipt; no fallback",
    )
    prior = json.loads(receipt_path.read_text(encoding="utf-8"))
    if independent:
        built, receipt = calibration.build(output)
        require(
            built == wheel and receipt == prior,
            "in-place independent artifact rebuild receipt mismatch",
        )
    else:
        # Used only for trusted builder→runtime transfer within the same Docker
        # build, where native compiler/headers are deliberately not shipped.
        receipt = prior
    require(
        receipt.get("wheel_name") == name
        and receipt.get("backport") == calibration.LOCAL
        and receipt.get("published_base") == calibration.BASE
        and receipt.get("native_abi_version") == calibration.BASE
        and receipt.get("official_release") is False
        and receipt.get("global_release_authorized") is False,
        "artifact identity mismatch",
    )
    require(
        receipt.get("upstream_commit") == calibration.UPSTREAM
        and receipt.get("upstream_patch_sha256") == calibration.PATCH_SHA
        and receipt.get("official_source_sha256") == calibration.SDIST_SHA
        and receipt.get("official_wheel_sha256") == calibration.OFFICIAL_WHEELS[tag][1],
        "official upstream provenance mismatch",
    )
    require(
        receipt.get("native_rebuild_byte_identical") is True
        and receipt.get("wheel_rebuild_byte_identical") is True
        and receipt.get("unchanged_official_payload_files") == 131,
        "missing deterministic native build/payload receipt",
    )
    require(
        receipt.get("python_version") == platform.python_version()
        and receipt.get("python_abi") == tag
        and receipt.get("build_glibc") == glibc
        and tuple(map(int, glibc.split(".")))
        >= tuple(map(int, receipt["minimum_extension_glibc"].split("."))),
        "artifact requires matching builder/runtime CPython and libc; no cross-platform fallback",
    )
    raw = wheel.read_bytes()
    require(
        calibration.sha(raw) == receipt.get("wheel_sha256"),
        "artifact wheel hash mismatch",
    )
    files = calibration.read_wheel(raw)
    calibration.record_validate(files, calibration.NEW_INFO + "RECORD")
    extension = "PIL/_imagingmath" + suffix
    require(
        receipt.get("patched_extension_path") == extension
        and calibration.sha(files[extension])
        == receipt.get("patched_extension_sha256"),
        "artifact native extension identity mismatch",
    )
    embedded = json.loads(files[calibration.NEW_INFO + "MHRN_BACKPORT.json"])
    require(
        all(receipt.get(k) == v for k, v in embedded.items()),
        "embedded artifact and builder receipt disagree",
    )
    return wheel, receipt, files


def lock_artifact(output: Path, wheel: Path, receipt: dict) -> None:
    # The constraint applies to *all* subsequent pip resolutions (including
    # editable/wheel installs). An incompatible dependency or unavailable
    # artifact must be a resolution failure, not a stock-wheel substitution.
    uri = wheel.as_uri()
    (output / "pillow.lock").write_text(
        f'Pillow @ {uri} --hash=sha256:{receipt["wheel_sha256"]}\n', encoding="utf-8"
    )
    (output / "pillow-constraint.txt").write_text(
        f'Pillow @ {uri}#sha256={receipt["wheel_sha256"]}\n', encoding="utf-8"
    )


def install_artifact(output: Path, wheel: Path, receipt: dict) -> None:
    lock_artifact(output, wheel, receipt)
    subprocess.run(
        [
            sys.executable,
            "-I",
            "-m",
            "pip",
            "install",
            "--no-index",
            "--no-deps",
            "--require-hashes",
            "--force-reinstall",
            "-r",
            str(output / "pillow.lock"),
        ],
        check=True,
        timeout=120,
    )


def environment_inventory():
    inventory = {}
    pillow = None
    for d in distributions():
        name = calibration.canonical(d.metadata["Name"])
        require(name not in inventory, "duplicate installed distribution: " + name)
        inventory[name] = d.version
        if name == "pillow":
            pillow = d
    require(
        pillow is not None and inventory.get("pillow") == calibration.LOCAL,
        "stock or unrecognized Pillow installed; no verified backport",
    )
    return inventory, pillow


def verify_runtime(output: Path, independent: bool):
    wheel, receipt, files = verified_artifact(output, independent)
    inventory, pillow = environment_inventory()
    root = Path(pillow.locate_file("")).resolve()
    calibration.verify_payload(root, files)
    direct = json.loads(pillow.read_text("direct_url.json"))
    url = urlparse(direct["url"])
    require(
        url.scheme == "file"
        and not url.netloc
        and Path(url2pathname(url.path)).resolve() == wheel.resolve(),
        "installed origin not exact local verified artifact",
    )
    require(
        direct.get("archive_info", {}).get("hashes", {}).get("sha256")
        == receipt["wheel_sha256"],
        "installed artifact hash not recorded by hash-locked pip",
    )
    import PIL
    import PIL._imagingmath as math_ext

    extension = receipt["patched_extension_path"]
    loaded = Path(math_ext.__file__).resolve()
    require(
        PIL.__version__ == calibration.BASE
        and Path(PIL.__file__).resolve() == root / "PIL/__init__.py"
        and loaded == root / extension
        and calibration.sha(loaded.read_bytes()) == receipt["patched_extension_sha256"],
        "actual loaded extension differs from verified artifact",
    )
    regression = """from PIL import Image,ImageMath; x=Image.new("I",(1,1),-(2**31)); y=Image.new("I",(1,1),-1); assert ImageMath.lambda_eval(lambda a:a["x"]/a["y"],x=x,y=y).getpixel((0,0))==-(2**31); assert ImageMath.lambda_eval(lambda a:a["x"]%a["y"],x=x,y=y).getpixel((0,0))==0"""
    subprocess.run([sys.executable, "-I", "-c", regression], check=True, timeout=10)
    subprocess.run([sys.executable, "-I", "-m", "pip", "check"], check=True, timeout=30)
    result = {
        **receipt,
        "decision": "VERIFIED_LINUX_TECHNICAL_RUNTIME_ONLY",
        "global_release_authorized": False,
        "independent_rebuild_verified": independent,
        "installed_wheel_and_record": "verified",
        "actual_native_regression": "passed",
        "actual_loaded_extension_sha256": calibration.sha(loaded.read_bytes()),
        "pip_check": "passed",
    }
    (output / "installed-receipt.json").write_text(
        json.dumps(result, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(result, sort_keys=True, indent=2))
    return result, inventory


def audit_runtime(output: Path, independent: bool):
    result, inventory = verify_runtime(output, independent)
    require(inventory.pop("mhrn-core", None) is not None, "local project not installed")
    inventory["pillow"] = calibration.BASE
    requirements = output / "actual-published-versions.txt"
    requirements.write_text(
        "".join(f"{name}=={version}\n" for name, version in sorted(inventory.items())),
        encoding="utf-8",
    )
    report = output / "strict-unfiltered-pip-audit.json"
    if report.exists():
        report.unlink()
    process = subprocess.run(
        [
            sys.executable,
            "-I",
            "-m",
            "pip_audit",
            "--no-deps",
            "--disable-pip",
            "-r",
            str(requirements),
            "-f",
            "json",
            "-o",
            str(report),
        ],
        timeout=240,
        capture_output=True,
        text=True,
    )
    require(report.is_file(), "strict scanner did not return fresh JSON")
    (output / "pip-audit-stderr.txt").write_text(process.stderr, encoding="utf-8")
    calibration.assert_audit(
        json.loads(report.read_text(encoding="utf-8")), inventory, process.returncode
    )
    signed_result = {
        **result,
        "pip_audit_unfiltered_exit": process.returncode,
        "published_advisory_remains_visible": calibration.CVE,
        "audited_published_packages": len(inventory),
        "skipped_packages": 0,
        "unmitigated_other_vulnerabilities": 0,
    }
    (output / "technical-audit-receipt.json").write_text(
        json.dumps(signed_result, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(signed_result, sort_keys=True, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action",
        choices=[
            "prepare",
            "verify",
            "install-attested",
            "verify-attested",
            "audit-attested",
        ],
    )
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    linux_platform()
    if args.action == "prepare":
        calibration.build(output)
        wheel, receipt, _ = verified_artifact(output)
        install_artifact(output, wheel, receipt)
    elif args.action == "verify":
        verify_runtime(output, True)
    elif args.action == "install-attested":
        wheel, receipt, _ = verified_artifact(output)
        install_artifact(output, wheel, receipt)
        verify_runtime(output, False)
    elif args.action == "verify-attested":
        verify_runtime(output, False)
    else:
        audit_runtime(output, False)


if __name__ == "__main__":
    main()
