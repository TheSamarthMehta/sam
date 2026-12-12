# Roles and Permissions

> Step 3 · Last updated: <date>
> Review: ⏳ Not yet
> Done so far: <Roles · Interview · Who sees what · Permissions: APT, BIL · Workflows: Appointment> — "All" when every part is done

## Roles
| Role | Who they are | Main work | Device | Users now | In 3 years | Online at once | Source |
|------|--------------|-----------|--------|-----------|------------|----------------|--------|
| <Receptionist> | <Front-desk staff at each branch> | <Books appointments, takes payments> | <Desktop> | <4> | <6> | <4> | <SRS §2.3> |
| <Doctor> | <The clinic's doctors> | <Sees patients, writes prescriptions> | <Both> | <5> | <8> | <5> | <SRS §2.3, User> |

**Totals:** <9> users now, about <14> in 3 years; at most <9> online at the same time (<NFR-02>).

**People who don't log in:** <Patient (gets SMS only)> — or "None".

- **Role:** a job in the new system, singular, in Title Case; its name is its ID (`conventions.md` §4). `System` isn't a role: it means the system does it by itself.
- **Device:** Desktop, Mobile or Both.
- **Online at once:** the most users of this role logged in at the same time, not the total; never more than "Users now".

## Who sees what
| Record | <Receptionist> | <Doctor> | Source |
|--------|----------------|----------|--------|
| <Patient> | <All> | <Own patients> | <SRS §2.3> |
| <Appointment> | <All> | <Own patients> | <SRS §4.1> |
| <Bill> | <All> | <—> | <SRS §5.2> |
| <Prescription> | <—> | <Own patients> | <BR-12> |

- **Record:** an entity of `docs/domain/entities.md`, by its name. Leave out the short lists to choose from (such as `Speciality` or `PaymentMode`): every role may see them.
- **In each cell:** `All` · `Own <what>` (`Own patients`, `Own branch`, `Own entries`) · `—` none · `?` not decided (its question is in Source).

## Permissions

✅ may do it · — may not · ? not decided: its question is in Source. One table per module, in the order of `docs/requirements/modules.md`. Every feature has a row, also the ones only the system does (all —, Scope `System`).

### <APT> — <Appointments>
| Feature | <Receptionist> | <Doctor> | Scope | Source |
|---------|----------------|----------|-------|--------|
| <F-APT-01 Book appointment> | <✅> | <—> | <—> | <SRS §4.2> |
| <F-APT-02 Cancel appointment> | <✅> | <?> | <Doctor: own patients> | <SRS §4.3; Doctor: (not decided: Q-14)> |
| <F-APT-05 Reminder SMS> | <—> | <—> | <System> | <SRS §4.6> |

- **Scope:** only where a role sees less or more here than its row in "Who sees what" says.
- **Source:** where the permission comes from: the SRS, a `BR-` rule of type Permission or Approval, `User`, an answered question (`Q-07`), or `Assumed (Q-NN)`; for a ?, `(not decided: Q-NN)`.

## Change History
| Date | Change | Reason |
|------|--------|--------|
| <date> | Created | Step 3 |
