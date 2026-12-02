"""Run the reference workflow, or pause and resume from a checkpoint."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import tempfile

from demo.runtime import Runtime
from demo.model_worker import ModelWorker


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, help="persistent checkpoint path")
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--worker", choices=("offline", "model"), default="offline",
                        help="offline by default; model sends only the synthetic fixture")
    parser.add_argument("--pause-after-reject", action="store_true")
    args = parser.parse_args()
    if (args.resume or args.pause_after_reject) and args.state is None:
        parser.error("pause and resume require --state")
    root = Path(__file__).parent
    contract = json.loads((root / "task_contract.json").read_text())
    records = json.loads((root / "sample_input.json").read_text())["records"]
    with tempfile.TemporaryDirectory() as directory:
        try:
            worker = ModelWorker() if args.worker == "model" else None
            runtime = Runtime(contract, records, args.state or Path(directory) / "state.json", worker)
            state = runtime.run(resume=args.resume, pause_after_reject=args.pause_after_reject)
        except (OSError, ValueError, TypeError, KeyError) as error:
            print(f"Runtime refused execution: {error}")
            return 1
        for event in state["events"]:
            print(f"Attempt {event['attempt']}: {event['status']}")
            for reason in event["feedback"]:
                print(f"  - {reason}")
        if state["status"] == "ACCEPTED":
            print(json.dumps(state["artifact"], indent=2))
            return 0
        return 0 if state["status"] == "REJECTED" and args.pause_after_reject else 1


if __name__ == "__main__":
    raise SystemExit(main())
