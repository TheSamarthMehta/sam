# Design System

> Step 0 · Last updated: <date>
> Filled in at setup. Brand colours and fonts are decided in step 7 (mockups). sam follows this file.

## UI kit
| Item | Value |
|---|---|
| UI kit | <UI kit> |
| Components folder | <path, or (decide in step 7)> |
| Layout | <for example: sidebar on the left — or (decide in step 7)> |

**Rule:** screens are built **only from the UI kit's components** and the project's shared components. If something is missing, add it once as a shared component, never as one-off code inside a screen.

## Brand
| Item | Value |
|---|---|
| Primary colour | (decide in step 7) |
| Fonts | (decide in step 7) |
| Logo | (decide in step 7) |
| Light / dark mode | (decide in step 7) |

## Devices
Devices: <Desktop + Mobile>

| Size | Width |
|---|---|
| Mobile | Below 768 px |
| Tablet | 768–1023 px |
| Desktop | 1024 px and above |

On mobile: the sidebar becomes a ☰ menu, tables become cards, and forms use one column.

## Every screen shows every state
Normal · Empty · Loading · Error · Validation errors · Each role's view

## Formats (locale: <India>)
| Thing | Shown as |
|---|---|
| Money | ₹1,25,000.00 (Indian grouping) |
| Phone | +91 98765 43210 |
| Date | 12-Dec-2026 |
| Time | 10:00 AM |
| Date and time | 12-Dec-2026, 10:00 AM |

## Messages
- Short and polite. Say what happened and what to do next: "This slot was just booked. Pick another one."
- No technical words in messages: no "error 409", no "null".

## Accessibility basics
- Every field has a visible label.
- Text is easy to read against its background (contrast at least 4.5 : 1).
- Everything works with the keyboard.
- Colour is never the only signal: add text or an icon.

## Change History
| Date | Change | Reason |
|------|--------|--------|
| <date> | Created from sam's defaults | Step 0 |
