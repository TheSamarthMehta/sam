# Design System

> Step 1 · Last updated: <date>
> Filled in by `/sam:init`. The brand (colours, fonts, logo) and the layout are decided in the first `/sam:build` or `/sam:mockup-screen`, before the first screen. sam follows this file.

## UI kit
| Item | Value |
|---|---|
| UI kit | <UI kit> |
| Components folder | <path, or (decide in the first `/sam:build`)> |
| Layout | <for example: sidebar on the left — or (decide in the first `/sam:build`)> |

**Rule:** screens are built **only from the UI kit's components** and the project's shared components. If something is missing, add it once as a shared component, never as one-off code inside a screen.

## Brand
| Item | Value |
|---|---|
| Primary colour | (decide in the first `/sam:build`) |
| Fonts | (decide in the first `/sam:build`) |
| Logo | (decide in the first `/sam:build`) |
| Light / dark mode | (decide in the first `/sam:build`) |

## Devices
Devices: <Desktop + Mobile>

| Size | Width |
|---|---|
| Mobile | Below 768 px |
| Tablet | 768–1023 px |
| Desktop | 1024 px and above |

On mobile: the sidebar becomes a ☰ menu, tables become cards, and forms use one column. A screen is one page that adapts to the phone, not two pages.

## Design levels

Every screen has a design level, in the screen list and in its spec's Basic Info. Every level uses the same UI kit and this file, so the app looks like one app: a level changes the polish, never what the screen does.

| Level | Use it for | What the screen gets |
|---|---|---|
| `basic` | Screens staff use now and then: master lists, settings, simple forms | The UI kit's components as they come. The normal, empty and error states. Works on desktop and mobile |
| `standard` (the default) | Most screens | Everything in basic, plus the loading and validation states, each role's view, the spacing and type below, and clear messages |
| `showcase` | Screens that sell the app or get the most use: login, each role's home, the main flow (booking, paying) | Everything in standard, plus a layout sketch in the spec, approved with the specs; polished details (a clear visual order, icons, pictures for empty states, small transitions); and screenshots on desktop and mobile, checked against the spec and this file and fixed, up to 2 rounds |

A mockup (`/sam:mockup-screen`) shows the states of its screen's design level, and gets screenshots on desktop and mobile at every level.

Changing the level of a built screen reworks only its look: its data, endpoints and tests stay.

## Spacing and type
| Item | Value |
|---|---|
| Spacing | <the UI kit's spacing scale, or (decide in the first `/sam:build`)> |
| Headings and text | <the UI kit's type scale, or (decide in the first `/sam:build`)> |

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
| <date> | Created from sam's defaults | Step 1 |
