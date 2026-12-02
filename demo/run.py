#!/usr/bin/env python3
"""Run the synthetic evidence-gated workflow."""

from __future__ import annotations

import json
from pathlib import Path

from runtime import validate, worker_draft


def main() -> int:
    fixture = json.loads((Path(__file__).parent / "sample_input.json").read_text())
    records = fixture["records"]

    first = worker_draft(records, corrected=False)
    first_errors = validate(first, records)
    print("Attempt 1: REJECTED")
    for reason in first_errors:
        print(f"  - {reason}")

    corrected = worker_draft(records, corrected=True)
    corrected_errors = validate(corrected, records)
    if corrected_errors:
        print("Attempt 2: REJECTED")
        for reason in corrected_errors:
            print(f"  - {reason}")
        return 1

    print("Attempt 2: ACCEPTED")
    count = corrected["claims"][0]["value"]
    print(f"  Synthetic sample contains {count} records.")
    print(json.dumps({"dataset": fixture["dataset"], **corrected}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
