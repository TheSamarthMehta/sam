# Open Questions

> Steps 1–3 · Last updated: <date>
> Questions for the client or the team, grouped by module.
> **To answer:** write the answer in the Answer column and change ⏳ Pending to ✅ Answered (don't type the `|` character), then run the command of the step in "Raised in" again (Step 1 = `/sam:init`, Step 2 = `/sam:db`, Step 3 = `/sam:build`): it applies the answers. Or type them after that command, for example `/sam:init Q-03: (b)`; item by item for a question with numbered items: `Q-08: 1 (a) · 2 (c)`; or for a list of our guesses: `Q-09: all right except 4 Owner`.
> When sam has put an answer into the documents, it ends the answer with "→ applied to <IDs> on <date>".

## General
| ID | Question | Why it matters | Related | Ask to | Priority | Status | Answer | Raised in |
|----|----------|----------------|---------|--------|----------|--------|--------|-----------|
| Q-01 | <Do the branches share one patient list, or does each branch keep its own?> | <Decides whether every record needs a branch> | <Overview: Size> | <Owner> | 🔴 High | ⏳ Pending | — | Step 1 |

## <APT> — <Appointments>
| ID | Question | Why it matters | Related | Ask to | Priority | Status | Answer | Raised in |
|----|----------|----------------|---------|--------|----------|--------|--------|-----------|
| Q-02 | <Can a patient cancel (a) any time, (b) up to 2 hours before, or (c) never online?> | <Decides the cancel button and the refund rule> | <F-APT-02, BR-04, SRS §4.3> | <Client> | 🔴 High | ⏳ Pending | — | Step 1 |

- **Sections:** questions about the whole system go under **General**. Step 1 adds one section per module when it writes the modules (`## <CODE> — <Module>`). Rows stay in ID order: a new question goes at the end of its section.
- **Priority:** 🔴 High (a screen or the database can't be designed without the answer, or a wrong guess has legal or money risk) · 🟡 Medium (changes details) · 🟢 Low (can be decided later)
- **Status:** ⏳ Pending · 🟠 Assumed (we assumed an answer; needs confirming) · ✅ Answered · ❌ Dropped (its Answer says where it went, such as "merged into Q-12, item 4")
- **Answer:** `—` while nobody has been asked · `Asked <date>: <who> will find out` once the user has passed it on · for 🟠 Assumed, what was assumed · an answer given for another person says who gave it: `The office manager, for the Owner: (a)`.
- **Ask to:** who can answer: a person or role on the client side (see "Who decides on the client side" in `docs/domain/overview.md`), or the team. `Client` until step 1 names the people. Legal and tax questions go to the business's own lawyer or CA if `overview.md` names one, otherwise to `Expert (lawyer or CA)`.

## Change History
| Date | Change | Reason |
|------|--------|--------|
| <date> | Created | Step <N> |
