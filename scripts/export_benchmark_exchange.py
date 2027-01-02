"""Export pre-existing Brian2 observations without launching a model."""

import argparse
import json
from pathlib import Path

from src.research.benchmark_exchange import export_brian2_archive


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    r = export_brian2_archive(a.source, a.out)
    print(
        json.dumps(
            {
                k: r[k]
                for k in (
                    "schema",
                    "source_experiment",
                    "rows",
                    "runs",
                    "new_measurement",
                    "EVID_promoted",
                )
            }
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
