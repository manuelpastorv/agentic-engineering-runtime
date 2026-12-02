# Reference architecture

The runtime separates **proposal** from **authority to accept**. A worker supplies an artifact; the runtime owns the contract, gates, state machine and acceptance transition. The worker receives a copy of the input to prevent accidental mutation of verifier-owned evidence.

## Execution contract and states

The JSON contract specifies a task identifier, permitted operation, allowed claim operators, required claims and maximum attempts. A malformed or incomplete proposal fails the policy gate before evidence verification. The separate verifier evaluates supported claims against the input fixture.

```mermaid
stateDiagram-v2
    [*] --> READY
    READY --> PROPOSED
    READY --> FAILED
    PROPOSED --> REJECTED
    PROPOSED --> VERIFIED
    REJECTED --> PROPOSED
    REJECTED --> FAILED
    VERIFIED --> ACCEPTED
    VERIFIED --> FAILED
    ACCEPTED --> [*]
    FAILED --> [*]
```

On rejection, the recorded reasons become the next worker input. Exhausting the attempt budget ends the run without an accepted artifact. An exception in the worker fails the task rather than silently passing.

Each transition writes a checkpoint with the input fingerprint, attempt counter, current artifact and event history. Resume validates the fingerprint and transition sequence and rechecks any verified or accepted artifact. Atomic replacement avoids a partially written checkpoint during an ordinary process interruption; it is not a transactional database or authenticated log.

## Boundaries and limitations

The sample has one writer and a trusted local runtime. Worker and verifier are separate components, not separate security principals. The operation field is an artifact-level policy: no external command, network call or tool is executed. A caller with filesystem access can rewrite checkpoint history; the input digest and consistency checks are not cryptographic authentication. Concurrent execution, crash durability across power loss, tool authorization and adaptive governance belong outside this small example. The optional model adapter submits only the synthetic fixture to a model API, returns a JSON proposal, and has no tool access; its response remains subject to the same gates.

No proprietary runtime code or customer material is used. The public health map is independent evidence of work, not proof of this sample's effectiveness at enterprise scale.
