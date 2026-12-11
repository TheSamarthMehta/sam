# Modules and Features

> Step 2 · Last updated: <date>
> Source: <SRS file name> (<N pages or sections>), read on <date> — or: User interview (no SRS)

## Modules
| Code | Module | What it covers | Main users | Features |
|------|--------|----------------|------------|----------|
| <APT> | <Appointments> | <Booking, changing and cancelling appointments> | <Patient, Receptionist> | <6> |
| <USR> | <Users & login> | <Login, passwords, profiles and user accounts> | <All users> | <5> |

## <APT> — <Appointments>
| ID | Feature | Description | Used by | Priority | Links | Source |
|----|---------|-------------|---------|----------|-------|--------|
| <F-APT-01> | <Book appointment> | <A patient or receptionist books a time slot with a doctor> | <Patient, Receptionist> | <Must> | <BR-01, LR-01, Q-03> | <SRS §4.2> |
| <F-APT-05> | <Reminder SMS> | <The system sends an SMS one day before the appointment> | <System> | <Should> | <LR-04> | <SRS §4.6> |

- **Features** (in the Modules table): how many features the module has, not counting removed ones.
- **Used by:** role names as the SRS says them for that action; a role the SRS doesn't name for it is marked "(assumed)". Step 3 defines the roles. `System` means the system does it by itself; it isn't a role.
- **Links:** the `BR-` and `LR-` rules, the NFRs that name the feature, and the `Q-` questions of the feature. They link back to it.

## Out of Scope
| What | Why | Source |
|------|-----|--------|
| <Online video consultation> | <Planned for a later phase> | <SRS §1.3> |

## Change History
| Date | Change | Reason |
|------|--------|--------|
| <date> | Created | Step 2 |
