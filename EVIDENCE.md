# Evidence ledger

Two different kinds of evidence, deliberately separated: a **reproducible synthetic runtime** and **reported results from a public project**. Neither is an enterprise productivity benchmark.

## Public project: evidence snapshot

Snapshot: [Peru Health Map at 66c32605](https://github.com/manuelpastorv/peru-health-map/tree/66c32605fd1263b65ee03f325aeb894e6aefe144). These values are transcribed from the cited public records at that revision; they are not recalculated by this repository.

| Measure | Reported result | Source and interpretation |
| --- | ---: | --- |
| District code reconciliation | 1,892 verified codes | [PHA-027](https://github.com/manuelpastorv/peru-health-map/blob/66c32605fd1263b65ee03f325aeb894e6aefe144/contracts/PHA-027.json). Exact national code set, not a count of working facilities. |
| Historical hospital-bed cells reconciled | 275/275 | [PHA-038](https://github.com/manuelpastorv/peru-health-map/blob/66c32605fd1263b65ee03f325aeb894e6aefe144/contracts/PHA-038.json). 25 territories × 11 years, 2012–2022; not current bed availability. |
| Annual bed totals matched | 11/11 | [PHA-038](https://github.com/manuelpastorv/peru-health-map/blob/66c32605fd1263b65ee03f325aeb894e6aefe144/contracts/PHA-038.json). Historical aggregate reconciliation. |
| Local JavaScript tests | 26/26 | [PHA-040 execution receipt](https://github.com/manuelpastorv/peru-health-map/blob/66c32605fd1263b65ee03f325aeb894e6aefe144/docs/EXECUTION_RECEIPT_PHA-040.md). Reported redesign-time run, not current repository-wide coverage. |
| Local Python tests | 46/46 | [PHA-040 execution receipt](https://github.com/manuelpastorv/peru-health-map/blob/66c32605fd1263b65ee03f325aeb894e6aefe144/docs/EXECUTION_RECEIPT_PHA-040.md). Same snapshot; not a claim of defect-free software. |
| Unsupported feature activation | Medicines and vulnerability remain blocked | [Product status](https://github.com/manuelpastorv/peru-health-map/blob/66c32605fd1263b65ee03f325aeb894e6aefe144/contracts/PRODUCT_STATUS.md). Deliberate non-activation where evidence is inadequate. |

Additional evidence: [PHA-027 published browser smoke](https://github.com/manuelpastorv/peru-health-map/actions/runs/46654010693), [PHA-038 reconciliation](https://github.com/manuelpastorv/peru-health-map/actions/runs/46681945437). Action links are identifiers recorded in the project artifacts; their continued availability is controlled by GitHub retention.

## Reference runtime: generate your own evidence

Run these commands from this repository:

```sh
python3 -m demo.walkthrough
python3 -m unittest discover -s tests -v
```

The walkthrough launches two independent Python processes, pauses after a rejected proposal, resumes from disk and derives proposal, rejection, verification and acceptance counts directly from the resulting event trace. It validates that one rejection and one verified acceptance occurred and refuses to report success otherwise.

The optional live model adapter is separately opt-in; its output and success rate are not represented by the deterministic offline demonstration.

## What is not measured

No claim is made about token savings, founder hours, comparative throughput, production autonomy, customer outcomes or accuracy outside the defined acceptance criteria. A test pass is evidence for a specific invariant, not proof of general correctness. Private commercial evidence is not required to reproduce this sample.
