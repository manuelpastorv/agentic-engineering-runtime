"""A small, offline reference runtime. No model or private implementation."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Protocol


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     allow_nan=False).encode()).hexdigest()


class Worker(Protocol):
    def propose(self, contract, records, feedback): ...


class ReferenceWorker:
    """A rule-based worker; reacts to feedback, not an LLM."""
    def propose(self, contract, records, feedback):
        claims = [{"field": "id", "operator": "count", "value": len(records)}]
        if not any("operational_status" in reason for reason in feedback):
            claims.append({"field": "operational_status", "operator": "all_equal",
                           "value": "open"})
        return {"operation": "publish_summary", "claims": claims}


def policy_gate(contract, artifact):
    if not isinstance(artifact, dict) or set(artifact) != {"operation", "claims"}:
        return ["artifact must contain exactly operation and claims"]
    if artifact["operation"] != contract["allowed_operation"]:
        return ["operation not authorized"]
    claims = artifact["claims"]
    if not isinstance(claims, list) or not claims:
        return ["nonempty claims required"]
    errors = []
    seen = set()
    for claim in claims:
        if not isinstance(claim, dict) or set(claim) != {"field", "operator", "value"}:
            errors.append("malformed claim")
            continue
        field, operator = claim["field"], claim["operator"]
        if not isinstance(field, str) or not isinstance(operator, str):
            errors.append("malformed field or operator")
            continue
        if contract["allowed_claims"].get(field) != operator:
            errors.append(f"unsupported claim: {field}/{operator}")
            continue
        if field in seen:
            errors.append(f"duplicate claim: {field}")
        seen.add(field)
        if operator == "count" and type(claim["value"]) is not int:
            errors.append("count must be an integer")
        if operator == "all_equal" and not isinstance(claim["value"], str):
            errors.append("all_equal value must be a string")
    if not set(contract["required_fields"]).issubset(seen):
        errors.append("required evidence claim missing")
    return errors


class EvidenceVerifier:
    """Separate verifier, recomputes values from the scoped fixture."""
    def verify(self, artifact, records):
        errors = []
        for claim in artifact["claims"]:
            field, op, value = claim["field"], claim["operator"], claim["value"]
            if not records or any(field not in row for row in records):
                errors.append(f"missing source evidence: {field}")
            elif op == "count" and len(records) != value:
                errors.append(f"count mismatch: {field}")
            elif op == "all_equal" and any(row[field] != value for row in records):
                errors.append(f"unsupported value: {field}")
        return errors


TRANSITIONS = {
    "READY": {"PROPOSED", "FAILED"},
    "PROPOSED": {"REJECTED", "VERIFIED", "FAILED"},
    "REJECTED": {"PROPOSED", "FAILED"},
    "VERIFIED": {"ACCEPTED", "FAILED"},
    "ACCEPTED": set(), "FAILED": set(),
}


class Runtime:
    def __init__(self, contract, records, checkpoint, worker=None):
        self.contract, self.records = contract, records
        self.path = Path(checkpoint)
        self.worker = worker if worker is not None else ReferenceWorker()
        self.verifier = EvidenceVerifier()
        if (not isinstance(contract, dict) or set(contract) !=
            {"task_id", "allowed_operation", "allowed_claims", "required_fields", "max_attempts"}
            or not isinstance(contract["task_id"], str)
            or contract["allowed_operation"] != "publish_summary"
            or not isinstance(contract["allowed_claims"], dict)
            or any(op not in ("count", "all_equal") for op in contract["allowed_claims"].values())
            or not isinstance(contract["required_fields"], list)
            or not contract["required_fields"]
            or any(not isinstance(f, str) or f not in contract["allowed_claims"]
                   for f in contract["required_fields"])
            or type(contract["max_attempts"]) is not int
            or not 1 <= contract["max_attempts"] <= 10):
            raise ValueError("invalid task contract")
        if not isinstance(records, list) or not records or any(not isinstance(r, dict) for r in records):
            raise ValueError("nonempty source records required")
        self.input_digest = digest({"contract": contract, "records": records})

    def _save(self, state):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(self.path.suffix + ".tmp")
        with tmp.open("w") as stream:
            json.dump(state, stream, indent=2, allow_nan=False)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, self.path)

    def _transition(self, state, target, **changes):
        if target not in TRANSITIONS[state["status"]]:
            raise ValueError(f"illegal transition: {state['status']} -> {target}")
        state.update(changes, status=target)
        state["events"].append({"status": target, "attempt": state["attempt"],
                                "feedback": list(state["feedback"])})
        self._save(state)

    def _validate(self, artifact):
        errors = policy_gate(self.contract, artifact)
        return errors or self.verifier.verify(artifact, self.records)

    def _load(self):
        state = json.loads(self.path.read_text())
        keys = {"input_digest", "status", "attempt", "feedback", "artifact", "events"}
        if (not isinstance(state, dict) or set(state) != keys
            or state["input_digest"] != self.input_digest
            or state["status"] not in TRANSITIONS
            or type(state["attempt"]) is not int
            or not 0 <= state["attempt"] <= self.contract["max_attempts"]
            or not isinstance(state["feedback"], list)
            or any(not isinstance(f, str) for f in state["feedback"])
            or not isinstance(state["events"], list)):
            raise ValueError("invalid checkpoint or changed contract/evidence")
        if not state["events"]:
            if (state["status"], state["attempt"], state["feedback"], state["artifact"]) != ("READY", 0, [], None):
                raise ValueError("invalid initial checkpoint")
            return state
        previous, attempts = "READY", 0
        for event in state["events"]:
            if not isinstance(event, dict) or set(event) != {"status", "attempt", "feedback"}:
                raise ValueError("invalid checkpoint event")
            target = event["status"]
            if (not isinstance(target, str) or type(event["attempt"]) is not int
                or not isinstance(event["feedback"], list)
                or any(not isinstance(f, str) for f in event["feedback"])
                or target not in TRANSITIONS[previous]):
                raise ValueError("invalid checkpoint transition")
            attempts += target == "PROPOSED"
            if event["attempt"] != attempts:
                raise ValueError("invalid attempt sequence")
            previous = target
        if (previous != state["status"] or attempts != state["attempt"]
            or state["events"][-1]["feedback"] != state["feedback"]):
            raise ValueError("inconsistent checkpoint")
        if state["status"] in {"VERIFIED", "ACCEPTED"} and self._validate(state["artifact"]):
            raise ValueError("checkpoint artifact no longer passes gates")
        return state

    def run(self, *, resume=False, pause_after_reject=False):
        if resume:
            state = self._load()
        else:
            if self.path.exists():
                raise ValueError("checkpoint exists; explicitly resume or use a new path")
            state = {"input_digest": self.input_digest, "status": "READY", "attempt": 0,
                     "feedback": [], "artifact": None, "events": []}
            self._save(state)
        while state["status"] not in {"ACCEPTED", "FAILED"}:
            status = state["status"]
            if status in {"READY", "REJECTED"}:
                if state["attempt"] >= self.contract["max_attempts"]:
                    self._transition(state, "FAILED")
                    break
                try:
                    # Isolate worker input from verifier-owned data.
                    contract, records, feedback = json.loads(json.dumps(
                        [self.contract, self.records, state["feedback"]]))
                    artifact = self.worker.propose(contract, records, feedback)
                    # Non-serializable worker outputs must never be accepted.
                    artifact = json.loads(json.dumps(artifact, allow_nan=False))
                except Exception:
                    self._transition(state, "FAILED", feedback=["worker failed"])
                    break
                self._transition(state, "PROPOSED", artifact=artifact,
                                 attempt=state["attempt"] + 1, feedback=[])
            elif status == "PROPOSED":
                errors = self._validate(state["artifact"])
                self._transition(state, "REJECTED" if errors else "VERIFIED", feedback=errors)
                if errors and pause_after_reject:
                    return state
            elif status == "VERIFIED":
                # Recheck before committing an accepted outcome.
                errors = self._validate(state["artifact"])
                self._transition(state, "FAILED" if errors else "ACCEPTED", feedback=errors)
        return state
