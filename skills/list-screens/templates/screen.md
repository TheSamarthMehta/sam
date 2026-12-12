# <SCR-APT-02>: <Appointment List>

> Steps 4–8 · Last updated: <date>

## 1. Basic Info
| Item | Value |
|------|-------|
| Module | <APT (Appointments)> |
| Kind | <List> |
| Features | <F-APT-02, F-APT-03, F-APT-04> |
| Records | <Appointment, Patient> |
| Who can open | <Receptionist, Doctor> |
| Device | <Both> |
| Status | 📝 Draft |
| Source | <SRS §4.3, §4.4> |

## 2. Purpose
<The day's appointments, to cancel or finish them.>

## 3. Fields
| Field | Type | Required | Validation | Source | DB Column |
|-------|------|----------|------------|--------|-----------|
| <Date> | <Filter: Date> | <Yes> | <Today, unless another day is chosen> | <SRS §4.3> | — |
| <Doctor> | <Filter: Dropdown> | <No> | <Only active doctors> | <SRS §4.3> | — |
| <Time> | <Column> | — | — | <SRS §4.3> | — |
| <Patient> | <Column> | — | — | <SRS §4.3> | — |
| <Stage> | <Column> | — | — | <docs/workflows/appointment.md> | — |

## 4. Buttons
| Button | Who sees it | What happens | Feature | Rules |
|--------|-------------|--------------|---------|-------|
| <Book new> | <Receptionist> | <Opens SCR-APT-01 Book Appointment> | — | — |
| <Cancel> | <Receptionist, Doctor (not decided: Q-14)> | <Booked → Cancelled; the patient gets an SMS> | <F-APT-02> | <BR-04> |
| <Finish visit> | <Doctor> | <Booked → Completed; the bill is made (F-BIL-01)> | <F-APT-03> | — |

## 5. Role Differences
- <Doctor: sees only their own patients' appointments (Who sees what).>
- <Receptionist: sees every appointment.>

## 6. Business Rules
- <BR-04: An appointment can be cancelled up to 2 hours before its time.>

## 7. Messages
| When | Message |
|------|---------|
| <Cancelled> | <"Appointment cancelled. The patient will get an SMS."> |
| <Too late to cancel (BR-04)> | <"The visit is less than 2 hours away, so it can't be cancelled now."> |
| <Nothing to show> | <"No appointments on this day."> |

## 8. Navigation
- Comes from: <the menu (Appointments)>
- Goes to: <SCR-APT-01 Book Appointment (Book new), SCR-APT-03 Appointment Details (a row)>

## 9. APIs Used
Step 6 fills this.

## 10. Open Questions
The questions live in `docs/requirements/open-questions.md`; this list only points to them.
- <Q-14: May doctors cancel appointments?>

## 11. Mockup & Approval
Step 7 fills this.

## 12. Development
Step 8 fills this.

## 13. Test Cases
Step 8 fills this.

## 14. Bugs
Step 8 fills this.

## Change History
| Date | Change | Reason |
|------|--------|--------|
| <date> | Created | Step 4 |
