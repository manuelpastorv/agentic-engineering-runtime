# Agentic Engineering Runtime

**A small public portfolio for evidence-driven software delivery.** This repository makes one engineering principle concrete: generated work should pass explicit, deterministic checks before it is accepted.

The implementation here is an intentionally small, synthetic example. It is not a release of a private runtime, an autonomous coding agent, or a production workflow.

## Run the demonstration

Requirements: Python 3.10 or newer; no third-party packages.

```sh
python3 demo/run.py
python3 -m unittest discover -s tests -v
```

The demo loads two fictional facility records, asks a deterministic worker stub to draft a summary, and checks each claim against the input evidence. The first draft includes an unsupported claim about operational status and is rejected. The worker stub removes it; the corrected draft passes. The output is stable across runs and contains no real health records.

This is a demonstration of a gated workflow, not a benchmark or a claim that an LLM autonomously produced the result.

## Conceptual architecture

```mermaid
flowchart LR
    I[Scoped task and synthetic inputs] --> W[Worker: proposes an artifact]
    W --> G{Deterministic evidence and policy gates}
    G -- reject with reasons --> W
    G -- accept --> A[Accepted artifact and audit trace]
    H[Human-defined scope and rules] --> W
    H --> G
```

See [the architecture note](ARCHITECTURE.md) for boundaries, failure behavior, and what this sample leaves out.

## Public work sample: Peru Health Map

[Peru Health Map](https://github.com/manuelpastorv/peru-health-map) is a separate public data product. Its public repository includes implementation contracts, execution receipts, data-source notes, and a deployed [map](https://manuelpastorv.github.io/peru-health-map/). Those materials can be inspected directly; this repository does not claim they were produced by the sample runtime above.

Selected evidence:

- [Product status and documented scope](https://github.com/manuelpastorv/peru-health-map/blob/main/contracts/PRODUCT_STATUS.md) describes deployed layers and limitations, including where evidence is insufficient to activate a layer.
- [PHA-027 contract](https://github.com/manuelpastorv/peru-health-map/blob/main/contracts/PHA-027.json) records acceptance criteria for exact territorial code matching and avoiding unsupported conclusions when no facility records match.
- [PHA-040 execution receipt](https://github.com/manuelpastorv/peru-health-map/blob/main/docs/EXECUTION_RECEIPT_PHA-040.md) documents the responsive redesign and its reported checks. It explicitly distinguishes local verification from public deployment verification.

These links are evidence of a public project and its published engineering artifacts, not independent validation of every product claim. Consult the linked records for their scope and caveats.

## What is public here

- A conceptual architecture and a small, runnable example of evidence checks and correction.
- Synthetic fixtures, deterministic tests, and a minimal CI workflow.
- Links to public Peru Health Map artifacts, with their original attribution and caveats.

No customer code or data, credentials, private prompts, policies, internal metrics, or proprietary orchestration logic are included.

## Repository map

```text
ARCHITECTURE.md          Conceptual system boundaries
demo/                    Synthetic input and deterministic workflow
tests/                   Unit tests for rejection and acceptance gates
.github/workflows/        Repeatable CI check
```

## Status

This is a public engineering sample. The demo validates its own narrow rules; it does not establish production readiness, model quality, customer outcomes, or performance improvements.
