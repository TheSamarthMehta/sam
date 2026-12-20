# API Rules

> Step 1 · Last updated: <date>
> sam's defaults. Change anything to fit the project; sam follows this file.

## 1. Every response has the same shape

Success:

```json
{ "success": true, "data": { "appointmentId": 5001 }, "message": "Appointment booked for 12 Dec, 10:00 AM" }
```

Error:

```json
{
  "success": false,
  "message": "Please fix the highlighted fields.",
  "errors": [ { "field": "appointmentDate", "message": "Pick today or a future date." } ]
}
```

- `message` is short and polite, and can be shown to the user as it is.
- `errors` has one entry per wrong field. Use `"field": null` for an error that isn't about one field.

## 2. Status codes
| Code | When |
|---|---|
| 200 | OK: read, update or delete worked |
| 201 | Created |
| 400 | Wrong input (validation failed) |
| 401 | Not logged in, or the login has expired |
| 403 | Logged in, but not allowed to do this |
| 404 | Not found (soft-deleted items count as not found) |
| 409 | Clashes with the current data: slot already taken, duplicate entry |
| 500 | Unexpected server error. Never show technical details to the user. |

## 3. Lists
- Always paginated: `?page=1&pageSize=20`. Default 20, maximum 100.
- Search: `?search=ramesh`
- Sort: `?sortBy=appointmentDate&sortDir=desc`
- Filter by field name: `?status=Booked&doctorId=5`
- The `data` of a list:

```json
{ "items": [], "page": 1, "pageSize": 20, "totalCount": 134 }
```

## 4. Formats
| Thing | Format | Example |
|---|---|---|
| Date | `YYYY-MM-DD` | `2026-12-12` |
| Date and time | ISO 8601, in UTC | `2026-12-12T04:30:00Z` |
| Money | Number with 2 decimals | `1250.00` |
| Yes/no | `true` / `false` | `true` |
| No value | `null`, not `""` | `null` |

The frontend shows dates and money in the locale's format (see `design-system.md`).

## 5. Security
- Every endpoint needs login, except those whose "Who can call" in their spec says **Public** (for example login and forgot password).
- The login token goes in the header: `Authorization: Bearer <token>`.
- Every API checks the user's **permission**, not just their role name. Hiding a button on the screen is not security; the API is the real check.
- Never return passwords, password hashes, tokens or secrets.
- Validate every input on the server, even if the screen already checked it.

## 6. Versions
Start without a version in the URL. If a breaking change is ever needed, add the new version as `/api/v2/...` and keep the old one working until every client has moved.

## Change History
| Date | Change | Reason |
|------|--------|--------|
| <date> | Created from sam's defaults | Step 1 |
