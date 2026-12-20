# Database Rules

> Step 1 · Last updated: <date>
> sam's defaults. Change anything to fit the project; sam follows this file.

## 1. Standard columns in every table
| SQL column | MongoDB field | Meaning |
|---|---|---|
| `id` | `_id` | Unique id |
| `created_at` | `createdAt` | When it was created (UTC) |
| `created_by` | `createdBy` | Who created it (user id) |
| `updated_at` | `updatedAt` | When it last changed (UTC) |
| `updated_by` | `updatedBy` | Who last changed it (user id) |
| `is_deleted` | `isDeleted` | Soft delete: marked as deleted, not removed |
| `is_active` | `isActive` | Switched off without deleting, for example a doctor on leave |

## 2. Data types
| Data | SQL Server | PostgreSQL | MySQL | MongoDB |
|---|---|---|---|---|
| Money | `DECIMAL(18,2)` | `NUMERIC(18,2)` | `DECIMAL(18,2)` | `Decimal128` |
| Names and text people type | `NVARCHAR(n)` | `VARCHAR(n)` | `VARCHAR(n)`, utf8mb4 | `String` |
| Long text | `NVARCHAR(MAX)` | `TEXT` | `TEXT` | `String` |
| Date and time | `DATETIME2`, in UTC | `TIMESTAMPTZ` | `DATETIME`, in UTC | `Date` |
| Date only | `DATE` | `DATE` | `DATE` | `Date` |
| Yes/no | `BIT` | `BOOLEAN` | `BOOLEAN` | `Boolean` |
| Id | `INT IDENTITY` (`BIGINT` for very large tables) | `INT GENERATED ALWAYS AS IDENTITY` | `INT AUTO_INCREMENT` | `ObjectId` |
| Phone numbers, postal codes (PIN, ZIP), ID numbers | Text, never a number (to keep leading zeros and the `+` country code) | Text | Text | `String` |

- Never use `FLOAT` or `REAL` for money: they cause rounding errors.

## 3. Rules
1. **Soft delete.** Business data is never really deleted: set `is_deleted`. Every query leaves deleted rows out.
2. **Master tables, not hard-coded lists.** Dropdown values (departments, cities, categories) live in tables, so an admin can add one without a code change.
3. **Statuses come from the workflows** (`docs/workflows/`). Store them as short codes such as `Booked`, with a check constraint or a status master table.
4. **Business rules in the database where possible:** unique keys, `NOT NULL`, check constraints and foreign keys. The code checks too; the database is the last guard.
5. **Indexes** on every foreign key and on every column often used to search, filter or sort.
6. **Save the value at the time.** A transaction copies values that can change later (price, tax rate, discount, address) into its own columns. Old bills must not change when today's tax rate (GST, VAT) changes.
7. **All times in UTC.** The screens convert them to local time.
8. **No secrets in plain text.** Passwords are stored only as strong hashes (bcrypt or Argon2). Sensitive personal data follows `docs/domain/legal-rules.md`.
9. **Names follow `naming-rules.md`.**
10. **Changes after approval.** A column or table that a screen needs later is added with the stack's migration, and its table file in `docs/database/tables/` is updated. Changing or removing one that exists is asked first: built screens may use it.

## 4. MongoDB only
- **Embed** child data when it is small, always read with its parent, and doesn't grow without limit (an order's lines). **Reference** it (store the id) when it is shared or keeps growing (patients, doctors).
- Give every collection a schema (Mongoose schema or JSON Schema validation).
- Use transactions for changes that touch several documents. They need a replica set.

## Change History
| Date | Change | Reason |
|------|--------|--------|
| <date> | Created from sam's defaults | Step 1 |
