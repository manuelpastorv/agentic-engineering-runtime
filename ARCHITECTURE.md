# Conceptual architecture

This diagram describes a general delivery pattern. It is not a disclosure of any private implementation.

```mermaid
flowchart TB
    S[Human-owned task scope and acceptance criteria]
    C[Context and approved source material]
    P[Worker proposes a change or artifact]
    V[Deterministic validation]
    R[Independent review or policy checks]
    D{All required gates pass?}
    F[Return explicit failure reasons]
    O[Accept artifact with evidence and trace]
    S --> P
    C --> P
    P --> V --> R --> D
    D -- No --> F --> P
    D -- Yes --> O
    S --> V
    S --> R
```

## Responsibilities

- **Scope:** a human defines the task, allowed inputs, and acceptance criteria.
- **Worker:** proposes an artifact. It may be a model, a person, or a deterministic component; this repository uses a deterministic stub.
- **Gates:** validate explicit invariants such as schema, allowed fields, and whether claims are supported by supplied evidence.
- **Correction:** a rejection returns concrete reasons to the worker. A retry is bounded; repeated failure stops the workflow.
- **Trace:** retain the input fixture, gate outcomes, and final artifact so the demonstration is reproducible.

## Failure behavior

The sample fails closed: a missing field or unsupported claim blocks acceptance. A passing gate means only that the sample's declared rules passed for this fixture. It does not prove the source is true, the rules are complete, or the output is useful in a real decision.

## Deliberate limits

There is no model API, tool execution, multi-agent coordination, secret handling, customer data, production deployment, or adaptive policy learning in this repository. Those capabilities should not be inferred from this conceptual overview.
