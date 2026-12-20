# Shared Endpoints

> Step 3 · Last updated: <date>

The endpoints that two or more screens use, written once, in the same format as a spec's section 10. Each screen's spec links here.

## <GET /api/doctors> — <Active doctors>
| Item            | Value |
|-----------------|-------|
| Who can call    | <Patient, Receptionist, Admin> |
| Used by screens | <SCR-APT-01, SCR-APT-02> |
| Tables used     | <doctors> |

Success (200):
```json
{ "success": true, "data": [ { "id": 5, "name": "Dr. Meera Shah" } ] }
```

| Error | When | Message |
|-------|------|---------|
| <401> | <Not logged in> | <"Please log in again."> |

- Rules checked: <—>
- After success: <—>

## Change History
| Date | Change | Reason |
|------|--------|--------|
| <date> | Created | Step 3 |
