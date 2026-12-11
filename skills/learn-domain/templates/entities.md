# Main Things (Entities)

> Step 1 · Last updated: <date>
> The business things this project deals with. These are not database tables yet: step 5 designs the tables.

## Summary
| Entity | What it is | Has stages? | Source |
|--------|------------|-------------|--------|
| <Appointment> | <A booked visit of a patient to a doctor> | <Yes> | <SRS §4.2> |

## <Appointment>
- **What it is:** <A booked visit of a patient to a doctor at a date and time.>
- **Identified by:** <Appointment number, e.g. APT-2026-00123; unique> — or "no business number" (a record only the system uses) — or "not given (Q-NN)"
- **Key information:** <patient, doctor, date, time slot, reason for visit>
- **Personal data:** <Yes: name, phone, health details (sensitive); children: No> — or "None"
- **Connected to:** <one Patient has many Appointments; one Doctor has many Appointments>
- **Stages:** <only the stages the sources name, in their words, e.g. Booked → Completed, or Cancelled (SRS §4.2); step 3 designs them> — or "Cancelled (SRS §4.3); others: step 3" — or "(step 3)" — or "None"
- **Rules:** <BR-01, BR-04>
- **Source:** <SRS §4.2, User>

## Change History
| Date | Change | Reason |
|------|--------|--------|
| <date> | Created | Step 1 |
