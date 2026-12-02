# Agentic Engineering Runtime

**From probabilistic agents to governed software delivery.**

A minimal reference implementation of contract-driven execution, deterministic policy enforcement, independent evidence verification and recoverable execution state. The engineering question is not whether an agent can produce an artifact, but whether a system can reliably decide when that artifact is ready.

I build AI-powered software delivery systems as an independent founder. This public sample isolates a small, generalizable part of that engineering approach; my production systems and client work remain private.

## Try it

Python 3.10+; no dependencies, keys or model API.

```sh
python3 -m demo.run
python3 -m unittest discover -s tests -v
```

The interchangeable offline worker proposes a summary of fictional facility records, including an unsupported claim about operational status. The policy gate rejects it. The worker receives the actual rejection reason and removes the unsupported claim. A separate verifier recomputes the remaining claim from the source records before acceptance. The runtime records the transitions and bounds the number of attempts.

Pause and resume in separate processes:

```sh
python3 -m demo.run --state .demo-state.json --pause-after-reject
python3 -m demo.run --state .demo-state.json --resume
```

The checkpoint binds the task contract and input evidence, preserves rejection feedback and rejects inconsistent state or a changed input. Use a new checkpoint path to start another run.

## Architecture

```mermaid
flowchart TD
    C[Task contract and scoped evidence] --> W[Interchangeable worker]
    W --> P{Policy gate}
    P -- pass --> V{Separate evidence verifier}
    P -- rejection --> R[Bounded recovery]
    V -- rejection --> R
    R -- feedback --> W
    R -- exhausted --> F[Failed]
    V -- pass --> A[Accepted artifact]
    W -. checkpoint .-> S[(Execution state)]
    R -. checkpoint .-> S
    A -. checkpoint .-> S
```

| Principle | Public implementation |
| --- | --- |
| Contract | Machine-readable scope, permitted operation, required claims, attempt budget |
| Governance | Fail-closed validation of proposed artifacts; no acceptance without a permitted operation and required claims |
| Independent verification | A separate deterministic component recomputes claims from source evidence |
| Continuity | Atomic checkpoint replacement, input fingerprint, validated state transitions and resume |
| Recovery | Feedback-driven retries with a hard attempt limit |
| Evidence | Reproducible offline tests for success, rejection, retry exhaustion, malformed artifacts and checkpoint integrity |

See [architecture and boundaries](ARCHITECTURE.md).

## Public work: Peru Health Map

[Live map](https://manuelpastorv.github.io/peru-health-map/) · [Source repository](https://github.com/manuelpastorv/peru-health-map)

A separate public data product for exploring territorial health evidence in Peru. It publishes engineering artifacts that make its implementation and limitations inspectable:

- [Territorial matching contract](https://github.com/manuelpastorv/peru-health-map/blob/main/contracts/PHA-027.json) — explicit acceptance criteria for exact territorial matching and unsupported conclusions.
- [Execution receipt](https://github.com/manuelpastorv/peru-health-map/blob/main/docs/EXECUTION_RECEIPT_PHA-040.md) — documented responsive redesign and reported verification.
- [Product status](https://github.com/manuelpastorv/peru-health-map/blob/main/contracts/PRODUCT_STATUS.md) — deployed scope, gaps and evidence limits.

These are public work samples, not a claim that this small reference runtime generated the map.

## Scope

The worker is a deterministic stub, not a live LLM. Verification covers the declared synthetic rules, not general truth or production readiness. The sample does not execute external tools, sandbox untrusted code, coordinate concurrent agents, or authenticate checkpoints. It assumes a trusted local process and single checkpoint writer. Private orchestration, optimization, prompts, domain policies and customer information are intentionally excluded.
