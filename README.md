# Agentic Engineering Runtime

**From probabilistic agents to governed software delivery.**

I build AI-powered software delivery systems as an independent founder in Peru. My focus is making agentic execution dependable: a model may propose work, but acceptance should be governed by explicit contracts, independently checkable evidence and recoverable state.

This repository publishes a minimal, runnable reference implementation of those principles, plus a real public project whose engineering decisions can be inspected. The commercial runtime and client work remain private.

[90-second walkthrough](#try-the-runtime) · [Architecture](ARCHITECTURE.md) · [Real-world case study](CASE_STUDY.md) · [Evidence ledger](EVIDENCE.md)

## Real-world application: Peru Health Map

[**Explore the live atlas**](https://manuelpastorv.github.io/peru-health-map/) · [Source repository](https://github.com/manuelpastorv/peru-health-map)

A national public-data product with explicit scope contracts, data reconciliation, browser checks, execution receipts and documented decisions not to publish unsupported layers.

[![Peru Health Map desktop atlas](https://github.com/manuelpastorv/peru-health-map/raw/66c32605fd1263b65ee03f325aeb894e6aefe144/docs/evidence/PHA-040/desktop.png)](https://manuelpastorv.github.io/peru-health-map/)

| Public evidence | Result reported by the project |
| --- | --- |
| Exact district code reconciliation | [1,892 codes](https://github.com/manuelpastorv/peru-health-map/blob/66c32605fd1263b65ee03f325aeb894e6aefe144/contracts/PHA-027.json) |
| Historical hospital-bed data matched to official PDF | [275/275 cells; 11/11 annual totals](https://github.com/manuelpastorv/peru-health-map/blob/66c32605fd1263b65ee03f325aeb894e6aefe144/contracts/PHA-038.json) |
| Redesign verification | [26 JS + 46 Python tests reported passing](https://github.com/manuelpastorv/peru-health-map/blob/66c32605fd1263b65ee03f325aeb894e6aefe144/docs/EXECUTION_RECEIPT_PHA-040.md) |
| Weak or inaccessible sources | [Medicine availability and vulnerability layers remain blocked](https://github.com/manuelpastorv/peru-health-map/blob/66c32605fd1263b65ee03f325aeb894e6aefe144/contracts/PRODUCT_STATUS.md) |

These are pinned public project records, not claimed productivity gains. [Read the decisions, denominators and limits](CASE_STUDY.md). The small runtime below did not generate the atlas.

## Try the runtime

Python 3.10+; standard library only.

```sh
python3 -m demo.walkthrough
python3 -m unittest discover -s tests -v
```

The offline walkthrough deliberately submits an unsupported claim about two fictional facility records. The policy gate rejects it; a checkpoint is saved and the process exits. A fresh process resumes, receives rejection feedback and submits a revised artifact. A separate verifier recomputes the evidence before acceptance. The walkthrough derives its counts directly from the recorded transitions.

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

| Principle | Reference implementation |
| --- | --- |
| Contract | Scope, permitted operation, required evidence, attempt budget |
| Enforcement | Malformed or unauthorized proposals cannot pass |
| Verification | A separate component recomputes claims from the source |
| Continuity | Atomic checkpoint replacement and validated resume |
| Recovery | Feedback-driven retries with a hard attempt limit |

## Optional: use a live model as the worker

The default is reproducible and offline. To try a live model, set your own `OPENAI_API_KEY` and `DEMO_MODEL` (a model supporting JSON object responses and max completion tokens), then run:

```sh
python3 -m demo.run --worker model
```

Only the bundled synthetic records, public contract and rejection feedback are sent to the API. The model has no tools and cannot bypass the same local gates. The model may pass on its first attempt, fail, or need a retry; rejection is not artificially forced. This option incurs API usage and depends on provider/model availability. Adapter behavior is covered by mocked transport tests, not a claim of a verified live API run.

## What this does not claim

This is a reference runtime, not an open-source release of my production system. Worker and verifier are separate components, not isolated security principals. The sample does not execute external tools, sandbox arbitrary code, authenticate checkpoints or coordinate concurrent agents. No proprietary orchestration, prompts, customer data or private performance measurements are included. See [architecture](ARCHITECTURE.md) and [evidence boundaries](EVIDENCE.md).
