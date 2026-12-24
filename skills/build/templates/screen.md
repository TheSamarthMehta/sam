# <SCR-APT-01>: <Book Appointment>

> Step 3 · Last updated: <date>

## 1. Basic Info
| Item         | Value |
|--------------|-------|
| Module       | <APT (Appointments)> |
| Kind         | <List · Form · Details · Dashboard · Report · Wizard · Other> |
| Features     | <F-APT-01> |
| Records      | <Appointment, Patient> |
| Who can open | <Patient, Receptionist> |
| Device       | <Desktop · Mobile · Both> |
| Design level | <basic · standard · showcase> |
| Browser test | <Yes (login) · Yes (money) · Yes (the main flow) · No> |
| Status       | 📝 Spec written |
| Source       | <SRS §4.2> |

## 2. Purpose
<One or two lines: who uses it, to do what.>

## 3. Requirements Covered
| Requirement | Met by | Tested by | Status |
|-------------|--------|-----------|--------|
| <F-APT-01> | <Book button · POST /api/appointments> | — | ⏳ |
| <BR-01> | <POST /api/appointments → 409 Slot taken> | — | ⏳ |

## 4. Fields
| Field | Type | Required | Validation | Source | DB Column |
|-------|------|----------|------------|--------|-----------|
| <Doctor> | <Dropdown> | <Yes> | <Only active doctors> | <SRS §4.2> | <appointments.doctor_id> |

## 5. Buttons
| Button | Who sees it | What happens | Feature | Rules |
|--------|-------------|--------------|---------|-------|
| <Book> | <Patient, Receptionist> | <(start) → Booked; an SMS goes out> | <F-APT-01> | <BR-01> |

## 6. Role Differences
- <Patient: the Patient field is filled with self and can't be changed>

## 7. Business Rules
- <BR-01: A doctor can't have two appointments in the same time slot>

## 8. Messages
| When | Message |
|------|---------|
| <Success> | <"Appointment booked for 12 Dec, 10:00 AM"> |

## 9. Navigation
- Comes from: <Dashboard>
- Goes to: <Appointment Details (after booking)>

## 10. Endpoints
Shared, in [shared.md](../../api/shared.md):
- <`GET /api/doctors`: the Doctor dropdown>

### <POST /api/appointments> — <Book Appointment>
| Item         | Value |
|--------------|-------|
| Who can call | <Patient, Receptionist> |
| Feature      | <F-APT-01> |
| Tables used  | <appointments, time_slots> |

Request:
```json
{ "doctorId": 5, "appointmentDate": "2026-12-12", "slotId": 3 }
```

Success (201):
```json
{ "success": true, "data": { "appointmentId": 5001, "status": "Booked" }, "message": "Appointment booked for 12 Dec, 10:00 AM" }
```

| Error | When | Message |
|-------|------|---------|
| <409> | <Slot already taken> | <"This slot was just booked. Pick another one."> |

- Rules checked: <BR-01>
- After success: <status → Booked; an SMS to the patient>

## 11. Layout
<Showcase screens only; leave this section out otherwise (the numbers don't change).>
```
<a sketch of the screen>
```

## 12. Tests
Written when the screen is built: T1, T2, …

## 13. Open Questions
The questions live in `docs/requirements/open-questions.md`; this list only points to them.
- <Q-14: Can a patient book for a family member?>

## 14. Build Record
| Item              | Value |
|-------------------|-------|
| Built on          | — |
| From spec version | — |
| Files             | — |
| Tests             | — |
| Screenshots       | — |
| Review            | — |

### Mockup
<Only for a screen made with `/sam:mockup-screen`; leave this part out otherwise.>

- Open it: <`npm run dev:mock`, then http://localhost:5173/appointments/book>
- Code: <`client/src/pages/appointments/`>

| State | Screenshots |
|-------|-------------|
| <Slot taken> | <[desktop](desktop/slot-taken.png) · [mobile](mobile/slot-taken.png)> |

- Review: <12-Dec-2026, Sonnet: 2 problems found, 2 fixed>

| Round | Date | Feedback | Kind | Status |
|-------|------|----------|------|--------|
| <1> | <12-Dec-2026> | <"Put the date before the doctor"> | <Look only · What the screen does · Endpoint · Database> | <⏳ Open · ✅ Done> |

| Approved by | Date |
|-------------|------|
| <Asha> | <13-Dec-2026> |

- Real check: <13-Dec-2026, as Patient and Receptionist: works with the real API>
- Normal build: <13-Dec-2026, no dummy data>

## 15. Bugs
| # | Bug | Found by | Priority | Status |
|---|-----|----------|----------|--------|

## Change History
| Date | Change | Reason |
|------|--------|--------|
| <date> | Spec written | Step 3 |
