"""A deterministic, synthetic example of evidence-gated artifact acceptance."""

from __future__ import annotations

from typing import Any


def worker_draft(records: list[dict[str, Any]], *, corrected: bool) -> dict[str, Any]:
    """Stand in for a worker; no model or external service is called."""
    claims = [
        {
            "field": "id",
            "operator": "count",
            "value": len(records),
        }
    ]
    if not corrected:
        claims.append(
            {
                "field": "operational_status",
                "operator": "all_equal",
                "value": "open",
            }
        )
    return {"claims": claims}


def validate(draft: dict[str, Any], records: list[dict[str, Any]]) -> list[str]:
    """Return deterministic rejection reasons; an empty list means these gates pass."""
    reasons: list[str] = []
    if not isinstance(draft.get("claims"), list):
        return ["claims must be a list"]

    allowed_operators = {"count", "all_equal"}
    for index, claim in enumerate(draft["claims"]):
        prefix = f"claim[{index}]"
        if claim.get("operator") not in allowed_operators:
            reasons.append(f"{prefix}: unsupported operator")
            continue
        field = claim.get("field")
        if any(field not in record for record in records):
            reasons.append(f"{prefix}: field '{field}' is not present in every input record")
            continue
        if claim["operator"] == "count" and claim.get("value") != len(records):
            reasons.append(f"{prefix}: count does not match the input records")
        if claim["operator"] == "all_equal" and any(
            record[field] != claim.get("value") for record in records
        ):
            reasons.append(f"{prefix}: value is not supported by every input record")
    return reasons
