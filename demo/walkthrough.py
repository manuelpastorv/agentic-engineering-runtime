"""A reproducible walkthrough: reject, stop, resume, verify, accept."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def main():
    with tempfile.TemporaryDirectory() as tmp:
        state = Path(tmp) / "state.json"
        base = [sys.executable, "-m", "demo.run", "--state", str(state)]
        print("1. Propose and reject; checkpoint survives process exit.", flush=True)
        subprocess.run(base + ["--pause-after-reject"], check=True)
        paused = json.loads(state.read_text())
        if paused["status"] != "REJECTED":
            raise RuntimeError("expected a rejected checkpoint")
        print("\n2. Resume in a new process; verify before acceptance.", flush=True)
        subprocess.run(base + ["--resume"], check=True)
        result = json.loads(state.read_text())
        statuses = [event["status"] for event in result["events"]]
        counts = {name.lower(): statuses.count(name)
                  for name in ("PROPOSED", "REJECTED", "VERIFIED", "ACCEPTED")}
        if result["status"] != "ACCEPTED" or counts != {
            "proposed": 2, "rejected": 1, "verified": 1, "accepted": 1
        }:
            raise RuntimeError("unexpected execution trace")
        print("\n3. Evidence derived from the checkpoint (synthetic, not a benchmark):")
        print(json.dumps({"attempts": result["attempt"], **counts,
                          "resumed_in_new_process": True}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
