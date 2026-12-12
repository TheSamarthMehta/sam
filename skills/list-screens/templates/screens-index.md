# Screens

> Steps 4–8 · Last updated: <date>
> Review: ⏳ Not yet
> Done so far: <Plan · Interview · Screens: APT, BIL · Not screens · Menus> — "All" when every part is done

## Screens

One table per module, in the order of `docs/requirements/modules.md`. Each screen has its own file in this folder, with the same Who can open, Features and Status.

### <APT> — <Appointments>
| Screen | Name | Kind | Who can open | Features | Status |
|--------|------|------|--------------|----------|--------|
| <SCR-APT-01> | <[Book Appointment](SCR-APT-01-book-appointment.md)> | <Form> | <Receptionist> | <F-APT-01> | 📝 Draft |
| <SCR-APT-02> | <[Appointment List](SCR-APT-02-appointment-list.md)> | <List> | <Receptionist, Doctor> | <F-APT-02, F-APT-03, F-APT-04> | 📝 Draft |

- **Kind:** List (find and open records) · Form (add or change one record) · Details (one record, with its moves as buttons) · Dashboard (a role's numbers and to-do lists) · Report (totals over time) · Wizard (a form in several steps) · Other
- **Who can open:** roles from `docs/roles.md`, by name; `Anyone` for a screen used before login (login, forgot password); `Every role` for one that every logged-in user has (change password).
- **Status:** 📝 Draft → 🗄️ DB Mapped → 🔌 APIs Defined → 🟡 Mockup Ready → ✅ Approved → 🔨 In Dev → 🧪 Testing → 🎉 Done (`conventions.md` §5).

## Not screens
| What | Kind | Features | How it is handled | Source |
|------|------|----------|-------------------|--------|
| <Reminder SMS> | <Message> | <F-APT-05> | <The system sends it the day before the visit> | <SRS §4.6> |
| <Free the unpaid slots> | <Automatic job> | <F-APT-06> | <Runs every 15 minutes (BR-05)> | <SRS §4.3> |
| <Bill PDF> | <Document> | <F-BIL-03> | <Made when a bill is saved; printed from SCR-BIL-02> | <SRS §5.2> |

- **Kind:** Message (SMS, WhatsApp, email) · Automatic job · Document (a PDF or printout with its own layout) · Link with another system · Other

## Menus

Each role's menu: its home screen first, then its screens by module. Screens opened from another screen (details, edit forms) aren't in the menus.

### <Receptionist>
- <Home: Appointment List (SCR-APT-02)>
- <Appointments: Book Appointment (SCR-APT-01)>

### <Doctor>
- <Home: Appointment List (SCR-APT-02)>

## Change History
| Date | Change | Reason |
|------|--------|--------|
| <date> | Created | Step 4 |
