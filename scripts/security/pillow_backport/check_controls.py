"""Local calibration negative acceptance regressions; no production mutation."""

from __future__ import annotations

import argparse
import json
import shutil
import tempfile
from copy import deepcopy
from importlib.metadata import distribution
from pathlib import Path

from calibrate import BASE, LOCAL, assert_audit, build, read_wheel, sha, verify_payload


def reject(label, fn, reason):
    try:
        fn()
    except RuntimeError as err:
        assert reason in str(err), (label, str(err))
        print(label, ": rejected as required:", err)
    else:
        raise AssertionError(label + " accepted unsafe state")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    root = args.output.resolve()
    receipt = json.loads((root / "local-audit-receipt.json").read_text())
    assert (
        receipt["decision"] == "LOCAL_BACKPORT_VERIFIED_ONLY"
        and receipt["global_release_authorized"] is False
    )
    wheel = root / receipt["wheel_name"]
    assert sha(wheel.read_bytes()) == receipt["wheel_sha256"]
    files = read_wheel(wheel.read_bytes())
    report = json.loads((root / "strict-unfiltered-pip-audit.json").read_text())
    expected = dict(
        line.split("==", 1)
        for line in (root / "actual-published-versions.txt").read_text().splitlines()
    )
    assert expected["pillow"] == BASE
    assert_audit(report, expected, 1)
    install = Path(distribution("pillow").locate_file("")).resolve()
    extension = receipt["patched_extension_path"]
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        payload = Path(tmp) / "payload"
        payload.mkdir()
        for folder in ("PIL", "pillow.libs", f"pillow-{LOCAL}.dist-info"):
            if (install / folder).is_dir():
                shutil.copytree(install / folder, payload / folder)
        verify_payload(payload, files)
        ext = payload / extension
        data = ext.read_bytes()
        ext.write_bytes(data[:-1] + bytes([data[-1] ^ 1]))
        reject(
            "installed patched binary changed",
            lambda: verify_payload(payload, files),
            "installed payload mismatch",
        )
        original = read_wheel(
            (root / "downloads" / receipt["official_wheel_name"]).read_bytes()
        )
        ext.write_bytes(original[extension])
        reject(
            "original vulnerable binary swapped in",
            lambda: verify_payload(payload, files),
            "installed payload mismatch",
        )
        ext.write_bytes(data)
        (payload / "PIL/unexpected.py").write_text("# no code, negative fixture\n")
        reject(
            "unexpected module payload",
            lambda: verify_payload(payload, files),
            "unexpected installed payload",
        )
    # Independently re-build authentic sources against deliberately wrong local
    # artifact bytes, in a disposable directory. Must reject, never replace.
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        scratch = Path(tmp)
        shutil.copytree(root / "downloads", scratch / "downloads")
        candidate = scratch / receipt["wheel_name"]
        broken = wheel.read_bytes()
        candidate.write_bytes(broken[:-1] + bytes([broken[-1] ^ 1]))
        reject("tampered local wheel", lambda: build(scratch), "existing wheel differs")
        stock = (scratch / "downloads" / receipt["official_wheel_name"]).read_bytes()
        candidate.write_bytes(stock)
        reject(
            "stock wheel disguised as local backport",
            lambda: build(scratch),
            "existing wheel differs",
        )
    bad = deepcopy(report)
    other = next(d for d in bad["dependencies"] if d["name"] != "pillow")
    other["vulns"] = [{"id": "TEST-UNMITIGATED-ADVISORY"}]
    reject(
        "unrelated vulnerability",
        lambda: assert_audit(bad, expected, 1),
        "unmitigated advisory",
    )
    bad = deepcopy(report)
    next(d for d in bad["dependencies"] if d["name"] == "pillow")[
        "skip_reason"
    ] = "unrecognized local version"
    reject(
        "scanner skips Pillow",
        lambda: assert_audit(bad, expected, 1),
        "audit skipped package",
    )
    bad = deepcopy(report)
    bad["dependencies"].pop(0)
    reject(
        "scanner leaves dependency out",
        lambda: assert_audit(bad, expected, 1),
        "coverage/version mismatch",
    )
    bad = deepcopy(report)
    next(d for d in bad["dependencies"] if d["name"] == "pillow")["vulns"] = []
    reject(
        "scanner silently loses known CVE",
        lambda: assert_audit(bad, expected, 0),
        "expected exact published-version CVE",
    )
    reject(
        "wrong scanner exit code",
        lambda: assert_audit(report, expected, 0),
        "expected exact published-version CVE",
    )
    print("10 negative acceptance checks passed and full actual strict report accepted")


if __name__ == "__main__":
    main()
