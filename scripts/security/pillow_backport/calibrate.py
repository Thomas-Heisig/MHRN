"""Scoped native engineering backport calibration, not a global release waiver.

The published Pillow 13.0.0 advisory remains visible. Rebuild only the native
ImageMath extension from authenticated official source and the pinned merged
upstream fix; preserve all other official wheel payload. Never claim manylinux.
"""

from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import io
import json
import os
import platform
import re
import shutil
import struct
import subprocess
import sys
import sysconfig
import tarfile
import tempfile
import tomllib
import urllib.request
import zipfile
from importlib.metadata import distributions
from pathlib import Path
from urllib.parse import urlparse

BASE = "13.0.0"
LOCAL = "13.0.0+mhrn.cve2026137940.1"
OLD_INFO = f"pillow-{BASE}.dist-info/"
NEW_INFO = f"pillow-{LOCAL}.dist-info/"
CVE = "CVE-2026-137940"
ALIAS = "GHSA-rr9w-vmjp-9cg9"
UPSTREAM = "f1d7ae17507a9131ee5f7599dd045a6ef4d40e08"
SDIST_SHA = "cdcd1ba258178f7356d74170c9a81ba4eab6a5d55748bc402a5a2a6fe6be3510"
SDIST_URL = "https://files.pythonhosted.org/packages/ce/a4/9cc30690a394a8305e8be4c9036aa16d0dfddadd09079860b582f562496d/pillow-13.0.0.tar.gz"
PATCH_SHA = "53975af1d4e10057ac91a745343b91dc259d60ce4ee101f68459c107fedce035"
PATCH = Path(__file__).with_name("upstream-f1d7ae175.patch.b64")
PRE_C = "ec159e5f604c49120db05879aecb50bf18e69a9ec71e1d765fb2315cfe5712a9"
POST_C = "d697d3af7939a965bd9d1d8778b4e5a65d9393cbaa9b74f8146e1f6a3de7d1dc"
PRE_TEST = "1132d404587303a603426713579428f5a6b38540afa2b31aaa62394320ae0253"
POST_TEST = "8290812cf8b36c3bd5dea0fb49f0768d475a9d24627d85e8c9c4dc591ef450d3"
OFFICIAL_WHEELS = {
    "cp312": (
        "https://files.pythonhosted.org/packages/e6/99/fdf65cc539e266ab93546c261bdf98411fe165c6e4e13f9dbf597097192b/pillow-13.0.0-cp312-cp312-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl",
        "42d63be3af4f9b951b199b0a9d23365d37ab14687e6d77b74940432c8515c4ca",
    ),
    "cp313": (
        "https://files.pythonhosted.org/packages/ef/fe/f5cdaa2d1c4086e757430f368c271a58ee29cfe7378e7ae7b9d964015c25/pillow-13.0.0-cp313-cp313-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl",
        "5f56499c1a74d2b862beb0c33b8016f99d095858455df9d21583bbbc1c15b582",
    ),
}
WINDOWS_WHEELS = {
    "cp312": (
        "https://files.pythonhosted.org/packages/ff/cd/73a79ecdc822076002eb24b5e1e4a530b0bb5310fcb6d239abbec877110b/pillow-13.0.0-cp312-cp312-win_amd64.whl",
        "ff3fe9eb621fbb9db4c4be33ab946f6bac5f98ab50ca8d3260503653656c961b",
    ),
    "cp313": (
        "https://files.pythonhosted.org/packages/d7/ed/1b16fb66a37e1b9e41370b93b2c614c7da761a5b2a41dc333f7af4639962/pillow-13.0.0-cp313-cp313-win_amd64.whl",
        "9dda0788a9932776a75d8bcc020076edc308ce2508b51f6739a45e3158b3fc42",
    ),
}


def require(condition: bool, reason: str) -> None:
    if not condition:
        raise RuntimeError(reason)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def digest_file(path: Path, expected: str) -> bytes:
    data = path.read_bytes()
    require(sha(data) == expected, "SHA-256 mismatch: " + path.name)
    return data


def canonical(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def record_value(b: bytes) -> str:
    return "sha256=" + base64.urlsafe_b64encode(
        hashlib.sha256(b).digest()
    ).decode().rstrip("=")


def record_validate(files: dict[str, bytes], record_name: str) -> None:
    rows = list(csv.reader(io.StringIO(files[record_name].decode("utf-8"))))
    require(
        len(rows) == len(files) and {r[0] for r in rows} == set(files),
        "wheel RECORD membership mismatch",
    )
    for path, hash_v, size in rows:
        require(
            (hash_v, size)
            == (
                ("", "")
                if path == record_name
                else (record_value(files[path]), str(len(files[path])))
            ),
            "wheel RECORD digest mismatch: " + path,
        )


def read_wheel(raw: bytes) -> dict[str, bytes]:
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names = [i.filename for i in z.infolist() if not i.is_dir()]
        require(len(names) == len(set(names)), "wheel duplicate entry")
        require(
            all(
                not Path(n).is_absolute()
                and ".." not in Path(n).parts
                and "\\" not in n
                for n in names
            ),
            "invalid wheel path",
        )
        return {name: z.read(name) for name in names}


def native_platform() -> tuple[str, str, str]:
    require(
        sys.platform in ("linux", "win32")
        and platform.machine().lower() in ("x86_64", "amd64")
        and platform.python_implementation() == "CPython"
        and struct.calcsize("P") == 8
        and sys.version_info[:2] in ((3, 12), (3, 13)),
        "unsupported platform; Linux/Windows x86_64 CPython 3.12/3.13 only, no stock fallback",
    )
    tag = f"cp{sys.version_info.major}{sys.version_info.minor}"
    suffix = sysconfig.get_config_var("EXT_SUFFIX")
    if sys.platform == "win32":
        require(suffix == f".{tag}-win_amd64.pyd", "unexpected Windows CPython ABI")
        require(sysconfig.get_platform() == "win-amd64", "unexpected Windows platform")
        return tag, suffix, platform.version()
    require(
        isinstance(suffix, str) and suffix == f".cpython-{tag[2:]}-x86_64-linux-gnu.so",
        "unexpected CPython ABI",
    )
    libc, version = platform.libc_ver()
    require(
        libc == "glibc" and tuple(map(int, version.split("."))) >= (2, 38),
        "unsupported glibc runtime; build on a matching supported environment",
    )
    return tag, suffix, version


def wheel_platform() -> str:
    return "win_amd64" if sys.platform == "win32" else "linux_x86_64"


def windows_toolchain() -> tuple[dict[str, str], str, str, str]:
    """Use a genuine installed x64 Visual Studio developer environment, not MinGW."""
    vswhere = (
        Path(os.environ["ProgramFiles(x86)"])
        / "Microsoft Visual Studio/Installer/vswhere.exe"
    )
    require(vswhere.is_file(), "Visual Studio Installer vswhere is unavailable")
    root = Path(
        subprocess.check_output(
            [
                str(vswhere),
                "-latest",
                "-products",
                "*",
                "-requires",
                "Microsoft.VisualStudio.Component.VC.Tools.x86.x64",
                "-property",
                "installationPath",
            ],
            text=True,
            timeout=30,
        ).strip()
    )
    vcvars = root / "VC/Auxiliary/Build/vcvars64.bat"
    require(
        root.is_absolute() and vcvars.is_file() and '"' not in str(vcvars),
        "MSVC x64 developer script unavailable",
    )
    cmd = os.environ.get("COMSPEC", r"C:\Windows\System32\cmd.exe")
    # Pass a raw Windows command line: cmd's quoting is not the CRT argument
    # quoting used by list2cmdline. /u emits the built-in SET output as UTF-16.
    require('"' not in cmd, "unexpected command interpreter path")
    out = subprocess.check_output(
        f'"{cmd}" /d /u /s /c "call "{vcvars}" >nul && set"',
        encoding="utf-16-le",
        errors="strict",
        timeout=60,
    )
    # Windows env keys are case insensitive. Do not retain compiler options inherited
    # via CL/_CL_/LINK/_LINK_ that could silently alter the exact build.
    env = {
        line.split("=", 1)[0].upper(): line.split("=", 1)[1]
        for line in out.splitlines()
        if "=" in line and not line.startswith("=")
    }
    for key in ("CL", "_CL_", "LINK", "_LINK_"):
        env.pop(key, None)
    env["SOURCE_DATE_EPOCH"] = "1795746232"
    require(
        env.get("VSCMD_ARG_TGT_ARCH", "").lower() == "x64", "MSVC target is not x64"
    )
    compiler = shutil.which("cl.exe", path=env.get("PATH", ""))
    dumpbin = shutil.which("dumpbin.exe", path=env.get("PATH", ""))
    require(bool(compiler) and bool(dumpbin), "MSVC compiler or dumpbin missing")
    require(
        Path(compiler).resolve().is_relative_to(root.resolve())
        and Path(dumpbin).resolve().is_relative_to(root.resolve()),
        "compiler/dumpbin outside verified Visual Studio installation",
    )
    version = subprocess.run(
        [compiler, "/Bv"],
        env=env,
        capture_output=True,
        text=True,
        errors="replace",
        timeout=30,
    )
    version_lines = (version.stdout + version.stderr).splitlines()
    info = next(
        (
            line.strip()
            for line in version_lines
            if "Microsoft" in line and "Version" in line and "x64" in line
        ),
        "",
    )
    require(bool(info), "cannot identify genuine x64 MSVC compiler")
    return env, compiler, dumpbin, info


def windows_pe_contract(
    path: Path, dumpbin: str, env: dict[str, str], tag: str
) -> list[str]:
    headers = subprocess.check_output(
        [dumpbin, "/nologo", "/headers", str(path)], env=env, text=True, timeout=30
    )
    require(
        re.search(r"8664 machine \(x64\)", headers, re.I) is not None,
        "native Windows extension is not x64",
    )
    exports = subprocess.check_output(
        [dumpbin, "/nologo", "/exports", str(path)], env=env, text=True, timeout=30
    )
    require(
        re.search(r"\bPyInit__imagingmath\b", exports) is not None,
        "compiled extension init symbol missing",
    )
    dependents = subprocess.check_output(
        [dumpbin, "/nologo", "/dependents", str(path)], env=env, text=True, timeout=30
    )
    dlls = sorted(
        {
            line.strip().lower()
            for line in dependents.splitlines()
            if re.fullmatch(r"\s*[A-Za-z0-9._-]+\.dll\s*", line, re.I)
        }
    )
    expected_python = f"python{tag[2:]}.dll"
    require(
        expected_python in dlls,
        "native extension does not import the exact CPython ABI",
    )
    require(
        all(
            d == expected_python
            or d
            in {
                "kernel32.dll",
                "ucrtbase.dll",
                "vcruntime140.dll",
                "vcruntime140_1.dll",
            }
            or re.fullmatch(r"api-ms-win-crt-[a-z0-9-]+\.dll", d)
            for d in dlls
        ),
        "unexpected native DLL dependency",
    )
    return dlls


def get_official(url: str, expected: str, destination: Path) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    if not destination.exists():
        # URLs are fixed official PyPI release-file references. All downloaded
        # bytes are authenticated by the pinned release SHA before consumption.
        with urllib.request.urlopen(url, timeout=60) as response:
            data = response.read(75 * 1024 * 1024 + 1)
        require(
            len(data) <= 75 * 1024 * 1024 and sha(data) == expected,
            "official download size/digest mismatch",
        )
        destination.write_bytes(data)
    digest_file(destination, expected)
    return destination


def build(output: Path) -> tuple[Path, dict]:
    tag, suffix, glibc = native_platform()
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    include = Path(sysconfig.get_paths()["include"])
    require(
        (include / "Python.h").is_file(),
        "matching Python development headers unavailable",
    )
    windows = sys.platform == "win32"
    if windows:
        env, compiler, dumpbin, compiler_version = windows_toolchain()
        require(bool(shutil.which("git")), "Git patch application tool unavailable")
        python_lib = Path(sys.base_prefix) / "libs" / f"python{tag[2:]}.lib"
        require(python_lib.is_file(), "matching CPython import library missing")
        url, wheel_sha = WINDOWS_WHEELS[tag]
    else:
        compiler = shutil.which("cc")
        require(
            bool(compiler)
            and bool(shutil.which("patch"))
            and bool(shutil.which("readelf")),
            "required native build tools missing",
        )
        compiler_version = subprocess.check_output(
            [compiler, "--version"], text=True, timeout=20
        ).splitlines()[0]
        env = dict(os.environ, SOURCE_DATE_EPOCH="1795746232", LC_ALL="C")
        url, wheel_sha = OFFICIAL_WHEELS[tag]
    original_name = url.rsplit("/", 1)[1]
    sdist = get_official(
        SDIST_URL, SDIST_SHA, output / "downloads" / "pillow-13.0.0.tar.gz"
    )
    original_wheel = get_official(url, wheel_sha, output / "downloads" / original_name)
    patch_bytes = base64.b64decode(
        PATCH.read_text(encoding="ascii").strip(), validate=True
    )
    require(sha(patch_bytes) == PATCH_SHA, "authentic upstream patch SHA mismatch")
    with tempfile.TemporaryDirectory(dir=output, prefix="native-build-") as tmp:
        tmp = Path(tmp)
        patch = tmp / "upstream.patch"
        patch.write_bytes(patch_bytes)
        with tarfile.open(sdist, "r:gz") as archive:
            # Refuse non-data paths and any paths outside the authenticated sdist root.
            entries = archive.getmembers()
            require(
                all(
                    Path(m.name).parts[0] == "pillow-13.0.0"
                    and (m.isfile() or m.isdir())
                    for m in entries
                ),
                "unexpected sdist archive entry",
            )
            archive.extractall(tmp, filter="data")
        source = tmp / "pillow-13.0.0"
        c = source / "src/_imagingmath.c"
        test = source / "Tests/test_imagemath_lambda_eval.py"
        digest_file(c, PRE_C)
        digest_file(test, PRE_TEST)
        if windows:
            # Git's patch parser is available on hosted Windows. Exact pre/post
            # hashes validate the authenticated patch; no manual source changes.
            subprocess.run(
                [
                    "git",
                    "-c",
                    "core.autocrlf=false",
                    "-c",
                    "core.eol=lf",
                    "apply",
                    "--check",
                    "--whitespace=nowarn",
                    str(patch),
                ],
                cwd=source,
                check=True,
                stdout=sys.stderr,
                timeout=30,
            )
            subprocess.run(
                [
                    "git",
                    "-c",
                    "core.autocrlf=false",
                    "-c",
                    "core.eol=lf",
                    "apply",
                    "--whitespace=nowarn",
                    str(patch),
                ],
                cwd=source,
                check=True,
                stdout=sys.stderr,
                timeout=30,
            )
        else:
            subprocess.run(
                [
                    "patch",
                    "--batch",
                    "--forward",
                    "--dry-run",
                    "--fuzz=0",
                    "-p1",
                    "-i",
                    str(patch),
                ],
                cwd=source,
                check=True,
                stdout=sys.stderr,
                timeout=30,
            )
            subprocess.run(
                ["patch", "--batch", "--forward", "--fuzz=0", "-p1", "-i", str(patch)],
                cwd=source,
                check=True,
                stdout=sys.stderr,
                timeout=30,
            )
        digest_file(c, POST_C)
        digest_file(test, POST_TEST)

        def compile_extension(path: Path) -> bytes:
            if windows:
                path.parent.mkdir(exist_ok=True)
                subprocess.run(
                    [
                        compiler,
                        "/nologo",
                        "/LD",
                        "/O2",
                        "/MD",
                        "/TC",
                        f"/I{include}",
                        f"/Fo{path.parent / 'imagingmath.obj'}",
                        f"/Fe{path}",
                        str(c),
                        "/link",
                        str(python_lib),
                        "/INCREMENTAL:NO",
                        "/Brepro",
                        f"/IMPLIB:{path.parent / 'imagingmath.lib'}",
                    ],
                    cwd=path.parent,
                    check=True,
                    env=env,
                    stdout=sys.stderr,
                    timeout=120,
                )
            else:
                subprocess.run(
                    [
                        compiler,
                        "-O2",
                        "-g0",
                        "-fPIC",
                        "-shared",
                        "-fvisibility=hidden",
                        "-fno-ident",
                        f"-ffile-prefix-map={tmp}=.",
                        f"-I{include}",
                        str(c),
                        "-o",
                        str(path),
                        "-lm",
                    ],
                    check=True,
                    env=env,
                    timeout=120,
                )
            return path.read_bytes()

        # On Windows the PE import library and DLL name can influence linker
        # output. Use the same module basename in two independent build dirs.
        first = (
            tmp / "first" / ("_imagingmath" + suffix)
            if windows
            else tmp / ("first" + suffix)
        )
        second = (
            tmp / "second" / ("_imagingmath" + suffix)
            if windows
            else tmp / ("second" + suffix)
        )
        patched = compile_extension(first)
        require(
            patched == compile_extension(second), "native rebuild not byte reproducible"
        )
        if windows:
            dlls = windows_pe_contract(first, dumpbin, env, tag)
            require(
                dlls == windows_pe_contract(second, dumpbin, env, tag),
                "Windows rebuild import contract differs",
            )
            native_receipt = {
                "platform": "Windows x86_64 local MSVC build",
                "build_windows": glibc,
                "native_dll_dependencies": dlls,
            }
        else:
            elf = subprocess.check_output(
                ["readelf", "--version-info", str(first)], text=True, timeout=30
            )
            versions = re.findall(r"Name: GLIBC_(\d+(?:\.\d+)+)", elf)
            require(bool(versions), "cannot verify native glibc version requirements")
            min_glibc = max(versions, key=lambda v: tuple(map(int, v.split("."))))
            require(
                tuple(map(int, glibc.split(".")))
                >= tuple(map(int, min_glibc.split("."))),
                "native runtime libc too old",
            )
            exports = subprocess.check_output(
                ["readelf", "--wide", "--dyn-syms", str(first)], text=True, timeout=30
            )
            require(
                "PyInit__imagingmath" in exports,
                "compiled extension init symbol missing",
            )
            native_receipt = {
                "build_glibc": glibc,
                "minimum_extension_glibc": min_glibc,
                "platform": "Linux x86_64 local build only; not a manylinux release",
            }
        # Preserve official upstream tests (including the authentic patched regression)
        # away from the project tree for the actual test step.
        tests_dir = output / "upstream-tests"
        if tests_dir.exists():
            # Avoid following external directories. Verify files instead of replacing.
            require(
                tests_dir.is_dir() and not tests_dir.is_symlink(),
                "unsafe test output path",
            )
        else:
            tests_dir.mkdir()
        for name in ("test_imagemath_lambda_eval.py", "test_imagemath_unsafe_eval.py"):
            p = source / "Tests" / name
            if p.is_file():
                dest = tests_dir / name
                if dest.exists():
                    require(
                        dest.is_file()
                        and not dest.is_symlink()
                        and dest.read_bytes() == p.read_bytes(),
                        "unexpected upstream test bytes",
                    )
                else:
                    dest.write_bytes(p.read_bytes())
    original = read_wheel(original_wheel.read_bytes())
    record_validate(original, OLD_INFO + "RECORD")
    extension = "PIL/_imagingmath" + suffix
    require(extension in original, "official wheel ABI extension missing")
    new = {}
    for name, data in original.items():
        if name == OLD_INFO + "RECORD":
            continue
        if name == extension:
            new[name] = patched
            continue
        if name.startswith(OLD_INFO):
            target = NEW_INFO + name.removeprefix(OLD_INFO)
            if target.endswith("/METADATA"):
                # Preserve the authenticated wheel's platform-native metadata
                # line endings; only the one exact version field may change.
                newline = b"\r\n" if windows else b"\n"
                old_version = f"Version: {BASE}".encode() + newline
                new_version = f"Version: {LOCAL}".encode() + newline
                require(
                    data.count(old_version) == 1,
                    "unexpected published version metadata",
                )
                data = data.replace(old_version, new_version, 1)
            if target.endswith("/WHEEL"):
                data = f"Wheel-Version: 1.0\nGenerator: mhrn-local-backport-calibration-1\nRoot-Is-Purelib: false\nTag: {tag}-{tag}-{wheel_platform()}\n\n".encode()
            new[target] = data
        else:
            new[name] = data
    unaffected = {n for n in original if not n.startswith(OLD_INFO) and n != extension}
    require(
        all(original[n] == new[n] for n in unaffected),
        "unexpected official payload mutation",
    )
    require(
        {n for n in new if not n.startswith(NEW_INFO)}
        == {n for n in original if not n.startswith(OLD_INFO)},
        "unexpected wheel payload membership",
    )
    manifest = {
        "backport": LOCAL,
        "published_base": BASE,
        "native_abi_version": BASE,
        "official_release": False,
        "publication_audit_version": BASE,
        "advisory": CVE,
        "upstream_commit": UPSTREAM,
        "upstream_patch_sha256": PATCH_SHA,
        "official_source_sha256": SDIST_SHA,
        "official_wheel_sha256": wheel_sha,
        "official_wheel_name": original_name,
        "original_extension_sha256": sha(original[extension]),
        "patched_extension_path": extension,
        "patched_extension_sha256": sha(patched),
        "unchanged_official_payload_files": len(unaffected),
        "compiler": compiler_version,
        "python_version": platform.python_version(),
        "python_abi": tag,
        **native_receipt,
        "native_rebuild_byte_identical": True,
    }
    new[NEW_INFO + "MHRN_BACKPORT.json"] = (
        json.dumps(manifest, sort_keys=True, indent=2) + "\n"
    ).encode()
    record = io.StringIO(newline="")
    w = csv.writer(record, lineterminator="\n")
    for name, data in sorted(new.items()):
        w.writerow([name, record_value(data), len(data)])
    w.writerow([NEW_INFO + "RECORD", "", ""])
    new[NEW_INFO + "RECORD"] = record.getvalue().encode()
    record_validate(new, NEW_INFO + "RECORD")

    def package() -> bytes:
        archive = io.BytesIO()
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for name, data in sorted(new.items()):
                info = zipfile.ZipInfo(name, date_time=(2026, 11, 27, 2, 23, 52))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o100644 << 16
                z.writestr(info, data)
        return archive.getvalue()

    raw = package()
    require(raw == package(), "wheel rebuild not byte reproducible")
    require(read_wheel(raw) == new, "wheel serialization mismatch")
    out = output / f"pillow-{LOCAL}-{tag}-{tag}-{wheel_platform()}.whl"
    if out.exists():
        require(
            out.is_file() and not out.is_symlink() and out.read_bytes() == raw,
            "existing wheel differs from independently rebuilt exact artifact",
        )
    else:
        out.write_bytes(raw)
    receipt = {
        **manifest,
        "wheel_sha256": sha(raw),
        "wheel_name": out.name,
        "wheel_rebuild_byte_identical": True,
        "global_release_authorized": False,
    }
    (output / "build-receipt.json").write_text(
        json.dumps(receipt, sort_keys=True, indent=2) + "\n"
    )
    # The locked local wheel cannot silently resolve any stock package.
    (output / "pillow.lock").write_text(
        f"Pillow @ {out.as_uri()} --hash=sha256:{receipt['wheel_sha256']}\n"
    )
    print(
        "Local backport build receipt (not official release): "
        + json.dumps(receipt, sort_keys=True),
        file=sys.stderr,
    )
    return out, receipt


def verify_payload(root: Path, files: dict[str, bytes]) -> None:
    for name, data in files.items():
        if name == NEW_INFO + "RECORD":
            continue
        p = root / name
        require(
            p.is_file()
            and not p.is_symlink()
            and p.resolve().is_relative_to(root.resolve())
            and p.read_bytes() == data,
            "installed payload mismatch: " + name,
        )
    rows = list(
        csv.reader(
            io.StringIO((root / (NEW_INFO + "RECORD")).read_text(encoding="utf-8"))
        )
    )
    require(len(rows) == len({r[0] for r in rows}), "duplicate installed RECORD")
    by_path = {r[0]: r[1:] for r in rows}
    for name, data in files.items():
        if name != NEW_INFO + "RECORD":
            require(
                by_path.get(name) == [record_value(data), str(len(data))],
                "installed RECORD mismatch: " + name,
            )
    require(
        by_path.get(NEW_INFO + "RECORD") == ["", ""],
        "installed RECORD self hash mismatch",
    )
    allowed_extra = {
        NEW_INFO + "RECORD",
        NEW_INFO + "INSTALLER",
        NEW_INFO + "direct_url.json",
        NEW_INFO + "REQUESTED",
    }
    for folder in ("PIL", "pillow.libs", NEW_INFO):
        for p in (root / folder).rglob("*"):
            if p.is_file():
                name = p.relative_to(root).as_posix()
                require(
                    name in files
                    or name in allowed_extra
                    or ("/__pycache__/" in name and name.endswith(".pyc")),
                    "unexpected installed payload: " + name,
                )


def assert_audit(report: dict, expected: dict[str, str], returncode: int) -> None:
    entries = report.get("dependencies")
    require(isinstance(entries, list), "missing audit results")
    seen = {}
    findings = []
    for dep in entries:
        name = canonical(dep["name"])
        require(name not in seen, "duplicate audit package")
        require(
            not dep.get("skip_reason") and isinstance(dep.get("vulns"), list),
            "audit skipped package " + name,
        )
        seen[name] = dep["version"]
        for vuln in dep["vulns"]:
            findings.append((name, dep["version"], vuln["id"]))
            require(
                name == "pillow"
                and dep["version"] == BASE
                and (
                    vuln["id"] == CVE
                    or vuln["id"] == ALIAS
                    and CVE in vuln.get("aliases", [])
                ),
                "unmitigated advisory: " + str(findings[-1]),
            )
    require(
        seen == expected,
        "audit coverage/version mismatch; actual dependency inventory differs",
    )
    require(
        len(findings) == 1 and returncode == 1,
        "expected exact published-version CVE (no silent skip or change); re-review current advisory",
    )


def verify_and_audit(output: Path) -> None:
    require(sys.flags.isolated == 1, "run under python -I to avoid import shadowing")
    # Independent deterministic rebuild authenticates the existing wheel; never
    # trust an external receipt or a claimed local version by itself.
    tag, suffix, _ = native_platform()
    expected_wheel = output / f"pillow-{LOCAL}-{tag}-{tag}-{wheel_platform()}.whl"
    require(
        expected_wheel.is_file(), "exact locally built artifact missing; no fallback"
    )
    wheel, receipt = build(output)
    files = read_wheel(wheel.read_bytes())
    record_validate(files, NEW_INFO + "RECORD")
    items = {}
    pillow = None
    for d in distributions():
        name = canonical(d.metadata["Name"])
        require(name not in items, "duplicate distribution " + name)
        items[name] = d.version
        if name == "pillow":
            pillow = d
    require(
        pillow is not None and items["pillow"] == LOCAL,
        "original or unknown Pillow installed",
    )
    project = Path(__file__).resolve().parents[3] / "pyproject.toml"
    with project.open("rb") as stream:
        version = tomllib.load(stream)["project"]["version"]
    require(
        items.pop("mhrn-core", None) == version,
        "unexpected MHRN source release metadata; re-review calibration",
    )
    items["pillow"] = BASE
    root = Path(pillow.locate_file("")).resolve()
    verify_payload(root, files)
    direct = json.loads(pillow.read_text("direct_url.json"))
    url = urlparse(direct["url"])
    require(
        url.scheme == "file"
        and not url.netloc
        and Path(urllib.request.url2pathname(url.path)).resolve() == wheel.resolve(),
        "installed source is not exact allowlisted local wheel",
    )
    require(
        direct.get("archive_info", {}).get("hashes", {}).get("sha256")
        == receipt["wheel_sha256"],
        "hash-locked direct wheel installation metadata missing",
    )
    import PIL
    import PIL._imagingmath as math_ext

    extension = receipt["patched_extension_path"]
    require(
        PIL.__version__ == BASE
        and Path(PIL.__file__).resolve() == root / "PIL/__init__.py"
        and Path(math_ext.__file__).resolve() == root / extension
        and sha(Path(math_ext.__file__).read_bytes())
        == receipt["patched_extension_sha256"],
        "actual loaded extension does not match verified payload",
    )
    regression = """from PIL import Image,ImageMath; x=Image.new("I",(1,1),-(2**31)); y=Image.new("I",(1,1),-1); assert ImageMath.lambda_eval(lambda a:a["x"]/a["y"],x=x,y=y).getpixel((0,0))==-(2**31); assert ImageMath.lambda_eval(lambda a:a["x"]%a["y"],x=x,y=y).getpixel((0,0))==0"""
    subprocess.run([sys.executable, "-I", "-c", regression], check=True, timeout=10)
    subprocess.run([sys.executable, "-I", "-m", "pip", "check"], check=True, timeout=30)
    requirements = output / "actual-published-versions.txt"
    requirements.write_text(
        "".join(f"{name}=={version}\n" for name, version in sorted(items.items())),
        encoding="utf-8",
    )
    report_path = output / "strict-unfiltered-pip-audit.json"
    if report_path.exists():
        report_path.unlink()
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
            str(report_path),
        ],
        timeout=240,
        capture_output=True,
        text=True,
    )
    require(report_path.is_file(), "audit did not return fresh JSON")
    (output / "pip-audit-stderr.txt").write_text(process.stderr, encoding="utf-8")
    assert_audit(
        json.loads(report_path.read_text(encoding="utf-8")), items, process.returncode
    )
    result = {
        **receipt,
        "decision": "LOCAL_BACKPORT_VERIFIED_ONLY",
        "official_pillow_release_fixed": False,
        "global_release_authorized": False,
        "pip_audit_unfiltered_exit": process.returncode,
        "published_advisory_remains_visible": CVE,
        "audited_published_packages": len(items),
        "skipped_packages": 0,
        "unmitigated_other_vulnerabilities": 0,
        "actual_native_regression": "passed",
        "installed_wheel_and_record": "verified",
    }
    (output / "local-audit-receipt.json").write_text(
        json.dumps(result, sort_keys=True, indent=2) + "\n"
    )
    print(json.dumps(result, sort_keys=True, indent=2))


def install_frozen(output: Path) -> None:
    """Install the exact native backport, never a stock wheel or a remote local-version match."""
    require(sys.flags.isolated == 1, "run under python -I to avoid import shadowing")
    require(sys.prefix != sys.base_prefix, "use a disposable virtual environment")
    wheel, receipt = build(output)
    require(sha(wheel.read_bytes()) == receipt["wheel_sha256"], "wheel hash mismatch")
    (output / "pillow-constraint.txt").write_text(
        f'Pillow @ {wheel.as_uri()}#sha256={receipt["wheel_sha256"]}\n',
        encoding="utf-8",
    )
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
    print("Frozen backport installed. Constrain every following resolver invocation:")
    print(str(output / "pillow-constraint.txt"))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["build", "install", "verify"])
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    if args.action == "build":
        print(build(output)[0])
    elif args.action == "install":
        install_frozen(output)
    else:
        verify_and_audit(output)


if __name__ == "__main__":
    main()
