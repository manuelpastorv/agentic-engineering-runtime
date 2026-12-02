# Field notes: Peru Health Map

**The engineering problem:** building a national public-data product without turning weak evidence into confident conclusions.

[Open the atlas](https://manuelpastorv.github.io/peru-health-map/) · [Public source](https://github.com/manuelpastorv/peru-health-map) · [Evidence snapshot](https://github.com/manuelpastorv/peru-health-map/tree/66c32605fd1263b65ee03f325aeb894e6aefe144)

The atlas is a public project in my independent software engineering practice. It brings together territorial health datasets, source caveats, maps and downloadable evidence. It illustrates the kind of work that motivates contract-driven engineering: not merely generating code, but deciding what is justified, what is testable and what should remain disabled.

## Three concrete decisions

| Problem | Acceptance boundary | Public evidence |
| --- | --- | --- |
| A district has no matching facility record | The territory must remain selectable; an empty registry match is not proof of no care. Reconcile exact administrative codes, never fuzzy-match names. | [PHA-027 contract](https://github.com/manuelpastorv/peru-health-map/blob/66c32605fd1263b65ee03f325aeb894e6aefe144/contracts/PHA-027.json), [catalog reconciliation run](https://github.com/manuelpastorv/peru-health-map/actions/runs/46648379656), [published smoke run](https://github.com/manuelpastorv/peru-health-map/actions/runs/46654010693) |
| A hospital-bed dataset is historical, not operational | Reconcile every territory-year cell to the official PDF and all annual totals before publication; label the historical scope. | [PHA-038 source audit](https://github.com/manuelpastorv/peru-health-map/blob/66c32605fd1263b65ee03f325aeb894e6aefe144/contracts/PHA-038.json), [reconciliation run](https://github.com/manuelpastorv/peru-health-map/actions/runs/46681945437) |
| A data source cannot support an intended feature | Keep it disabled, record the failed acquisition and do not manufacture values. | [Product status](https://github.com/manuelpastorv/peru-health-map/blob/66c32605fd1263b65ee03f325aeb894e6aefe144/contracts/PRODUCT_STATUS.md) records blocked medicine availability and vulnerability layers alongside working features. |

A fourth example concerns delivery quality: the [PHA-040 redesign contract](https://github.com/manuelpastorv/peru-health-map/blob/66c32605fd1263b65ee03f325aeb894e6aefe144/contracts/PHA-040.json) specifies mobile, accessibility and evidence-preservation requirements. Its [execution receipt](https://github.com/manuelpastorv/peru-health-map/blob/66c32605fd1263b65ee03f325aeb894e6aefe144/docs/EXECUTION_RECEIPT_PHA-040.md) records local test counts and visual checks, including outstanding scan findings. It does not claim the global accessibility scan is clean.

[Mobile screenshot](https://github.com/manuelpastorv/peru-health-map/blob/66c32605fd1263b65ee03f325aeb894e6aefe144/docs/evidence/PHA-040/mobile.png) · [Desktop screenshot](https://github.com/manuelpastorv/peru-health-map/blob/66c32605fd1263b65ee03f325aeb894e6aefe144/docs/evidence/PHA-040/desktop.png)

## From project evidence to runtime design

The useful abstraction is a task contract, a worker that can propose changes, a separate acceptance decision, a trace of evidence and a defined response to failure. The synthetic example in this repository isolates those mechanics so they are inspectable without customer data or proprietary implementation.

I also apply this engineering approach in private commercial software work. Client identities, implementation details and internal operational metrics are deliberately omitted. This case study is based on public artifacts, not a claim that the reference runtime generated the atlas, that all work was autonomous, or that productivity has been independently measured.

See [the evidence ledger](EVIDENCE.md) for denominators, links and limitations.
