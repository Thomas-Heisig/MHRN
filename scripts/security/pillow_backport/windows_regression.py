"""Synthetic Windows-only stock/patched native arithmetic regression proof."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

# The child runs only an internally constructed 1x1 image. Suppress Windows
# crash UI so the expected stock native exception cannot hang a hosted runner.
CHILD = r"""
import ctypes, hashlib, sys
from pathlib import Path
ctypes.windll.kernel32.SetErrorMode(0x0001 | 0x0002)
root, digest, op = sys.argv[1:]
sys.path.insert(0, root)
from PIL import Image, ImageMath, _imagingmath
actual = Path(_imagingmath.__file__).resolve()
assert actual.is_relative_to(Path(root).resolve())
assert hashlib.sha256(actual.read_bytes()).hexdigest() == digest
print('VERIFIED_NATIVE_EXTENSION', flush=True)
x = Image.new('I', (1, 1), -(2**31))
y = Image.new('I', (1, 1), -1)
if op == 'div':
    value = ImageMath.lambda_eval(lambda a: a['x'] / a['y'], x=x, y=y).getpixel((0, 0))
    assert value == -(2**31)
else:
    value = ImageMath.lambda_eval(lambda a: a['x'] % a['y'], x=x, y=y).getpixel((0, 0))
    assert value == 0
print('PATCHED_VALUE', value, flush=True)
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if sys.platform != "win32":
        raise RuntimeError("actual Windows native regression requires Windows")
    output = args.output.resolve()
    receipt = json.loads(
        (output / "local-audit-receipt.json").read_text(encoding="utf-8")
    )
    from PIL import _imagingmath

    patched_root = Path(_imagingmath.__file__).resolve().parent.parent
    checks = []
    for variant, root, digest in (
        (
            "official-stock",
            output / "original-install",
            receipt["original_extension_sha256"],
        ),
        ("verified-backport", patched_root, receipt["patched_extension_sha256"]),
    ):
        for op in ("div", "mod"):
            proc = subprocess.run(
                [sys.executable, "-I", "-c", CHILD, str(root), digest, op],
                text=True,
                capture_output=True,
                timeout=20,
            )
            if "VERIFIED_NATIVE_EXTENSION" not in proc.stdout:
                raise RuntimeError(f"{variant} {op}: exact native module not observed")
            # STATUS_INTEGER_DIVIDE_BY_ZERO / STATUS_INTEGER_OVERFLOW are
            # Windows structured-exception status codes, not a generic failure.
            status = proc.returncode & 0xFFFFFFFF
            if variant == "official-stock":
                if status not in (0xC0000094, 0xC0000095):
                    raise RuntimeError(
                        f"stock {op}: expected native exception not observed: {status:#x}"
                    )
            elif (
                status != 0
                or f"PATCHED_VALUE {-2147483648 if op == 'div' else 0}"
                not in proc.stdout
            ):
                raise RuntimeError(f"patched {op}: exact defined result not observed")
            checks.append(
                {
                    "variant": variant,
                    "operator": op,
                    "exit_status": f"{status:#010x}",
                    "extension_sha256": digest,
                }
            )
    data = {
        "synthetic_only": True,
        "global_release_authorized": False,
        "checks": checks,
    }
    (output / "windows-stock-patched-regression.json").write_text(
        json.dumps(data, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(data, sort_keys=True))


if __name__ == "__main__":
    main()
