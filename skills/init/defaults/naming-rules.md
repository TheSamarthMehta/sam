# Naming Rules

> Step 1 · Last updated: <date>
> sam's defaults. Change anything to fit the project; sam follows this file.

## Database — SQL (SQL Server, PostgreSQL, MySQL)
| Thing | Rule | Example |
|---|---|---|
| Table | Plural, lowercase, snake_case | `appointments`, `time_slots` |
| Column | Lowercase, snake_case | `appointment_date` |
| Primary key | `id` | `id` |
| Foreign key column | `<singular table name>_id` | `doctor_id` |
| Yes/no column | Starts with `is_` or `has_` | `is_active` |
| Date and time | Ends with `_at` | `created_at` |
| Date only | Ends with `_date` | `appointment_date` |
| Unique key | `uq_<table>_<columns>` | `uq_appointments_doctor_id_appointment_date_slot_id` |
| Index | `ix_<table>_<columns>` | `ix_appointments_patient_id` |
| Foreign key constraint | `fk_<table>_<referenced table>` | `fk_appointments_doctors` |
| Master (lookup) table | Plural, like any other table | `departments` |

## Database — MongoDB
| Thing | Rule | Example |
|---|---|---|
| Collection | Plural, camelCase | `appointments`, `timeSlots` |
| Field | camelCase | `appointmentDate` |
| Id | `_id` | `_id` |
| Reference to another document | `<singular name>Id` | `doctorId` |
| Yes/no field | Starts with `is` or `has` | `isActive` |
| Date and time | Ends with `At` | `createdAt` |
| Date only | Ends with `Date` | `appointmentDate` |

## APIs
| Thing | Rule | Example |
|---|---|---|
| Resource URL | `/api/<plural, kebab-case>` | `/api/time-slots` |
| One item | `/api/<plural>/{id}` | `/api/appointments/5001` |
| Action on an item | `/api/<plural>/{id}/<verb>` | `/api/appointments/5001/cancel` |
| JSON fields | camelCase | `appointmentDate` |
| Query parameters | camelCase | `?pageSize=20` |

## Code
Follow each language's usual style:

| Language | Classes, types, components | Methods, functions | Variables | Files |
|---|---|---|---|---|
| C# | PascalCase | PascalCase | camelCase; private fields `_camelCase` | `PascalCase.cs` |
| TypeScript / JavaScript | PascalCase | camelCase | camelCase | React components `PascalCase.tsx`; others as the framework does |
| Java | PascalCase | camelCase | camelCase | `PascalCase.java` |
| Python | PascalCase | snake_case | snake_case | `snake_case.py` |
| PHP | PascalCase | camelCase | camelCase | `PascalCase.php` |

## sam's document IDs
Fixed by sam and the same in every project (`F-APT-01`, `BR-01`, `SCR-APT-01`, …). They can't be changed here.

## Change History
| Date | Change | Reason |
|------|--------|--------|
| <date> | Created from sam's defaults | Step 1 |
