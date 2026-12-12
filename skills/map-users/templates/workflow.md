# Workflow: <Appointment>

> Step 3 · Last updated: <date> · Entity: `<Appointment>` (`docs/domain/entities.md`)

<One or two sentences: what moves through these stages, from the first stage to the last.>

## Stages
| Stage | Meaning | Final? | Source |
|-------|---------|--------|--------|
| <Booked> | <A slot is taken for the patient> | <No> | <SRS §4.2> |
| <Completed> | <The doctor has seen the patient> | <Yes> | <SRS §4.2> |
| <Cancelled> | <The visit won't happen> | <Yes> | <SRS §4.3> |

## Moves
| From | To | What happens | Who | Feature | Rules | Happens by itself | Source |
|------|----|--------------|-----|---------|-------|-------------------|--------|
| <(start)> | <Booked> | <A slot is booked> | <Receptionist> | <F-APT-01> | <BR-01> | <SMS to the patient (F-APT-05)> | <SRS §4.2> |
| <Booked> | <Completed> | <The visit is finished> | <Doctor> | <F-APT-04> | <—> | <The bill is made (F-BIL-01)> | <SRS §4.4> |
| <Booked> | <Cancelled> | <Not paid within 2 hours> | <System> | <F-APT-06> | <BR-05> | <The slot is free again> | <SRS §4.3> |

- **Who:** a role from `docs/roles.md`, or `System` when time or another event makes the move. The role must have ✅ for the move's feature in the permissions table. Not decided yet: `(not decided: Q-NN)`. One role decided and others not: `<Role> (others not decided: Q-NN)`. Notes go in brackets: outside them, only role names.
- **Rules:** the `BR-` rules that must hold, such as a limit, a deadline or an approval.
- **Happens by itself:** messages sent and records made or changed, with their feature IDs.

## Diagram

```mermaid
stateDiagram-v2
    [*] --> Booked: Book (Receptionist)
    Booked --> Completed: Finish the visit (Doctor)
    Booked --> Cancelled: Not paid in 2 hours (System)
    Completed --> [*]
    Cancelled --> [*]
```

## Not allowed
- <Completed → Booked: a finished visit can't be reopened (BR-09).>

## Not decided
<Moves and stages that wait for a ⏳ Pending decision, each with its question. They go into the Moves table and the diagram once the question is answered. "Nothing" if there are none.>
- <Booked → No-show: whether a patient who doesn't come is marked, and by whom (Q-21).>

## Change History
| Date | Change | Reason |
|------|--------|--------|
| <date> | Created | Step 3 |
