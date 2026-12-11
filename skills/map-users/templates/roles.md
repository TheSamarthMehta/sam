# Roles and Permissions

> Step 3 · Last updated: <date>
> Review: ⏳ Not yet
> Done so far: <Roles · Interview · Permissions: APT, BIL · Workflows: Appointment> — "All" when every part is done

## Roles
| Role | Who they are | Main work | Sees | Device | Users now | In 3 years | Online at once | Source |
|------|--------------|-----------|------|--------|-----------|------------|----------------|--------|
| <Receptionist> | <Front-desk staff at each branch> | <Books appointments, takes payments> | <Own branch> | <Desktop> | <4> | <6> | <4> | <SRS §2.3> |
| <Doctor> | <The clinic's doctors> | <Sees patients, writes prescriptions> | <Own patients> | <Both> | <5> | <8> | <5> | <SRS §2.3, User> |

**Totals:** <9> users now, about <14> in 3 years; at most <9> online at the same time (<NFR-02>).

**People who don't log in:** <Patient (gets SMS only)> — or "None".

- **Role:** a job in the new system, singular, in Title Case; its name is its ID (`conventions.md` §4). `System` isn't a role: it means the system does it by itself.
- **Sees:** which records the role sees: `All records`, `Own branch`, `Own patients`, `Own entries` …
- **Device:** Desktop, Mobile or Both.
- **Online at once:** the most users of this role logged in at the same time, not the total.

## Permissions

✅ may do it · — may not · ? not decided: its question is in Source. One table per module, in the order of `docs/requirements/modules.md`. Every feature has a row, also the ones only the system does (all —, Scope `System`).

### <APT> — <Appointments>
| Feature | <Receptionist> | <Doctor> | Scope | Source |
|---------|----------------|----------|-------|--------|
| <F-APT-01 Book appointment> | <✅> | <—> | <—> | <SRS §4.2> |
| <F-APT-02 Cancel appointment> | <✅> | <?> | <Doctor: own patients> | <SRS §4.3; Doctor: Q-14> |
| <F-APT-05 Reminder SMS> | <—> | <—> | <System> | <SRS §4.6> |

- **Scope:** only where a role sees less or more here than its "Sees" says.
- **Source:** where the permission comes from: the SRS, a `BR-` rule of type Permission or Approval, `User`, an answered question (`Q-07`), or `Assumed (Q-NN)`.

## Change History
| Date | Change | Reason |
|------|--------|--------|
| <date> | Created | Step 3 |
