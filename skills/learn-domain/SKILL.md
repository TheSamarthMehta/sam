---
name: learn-domain
description: Step 1 of sam. Learns how the project's business works, from the SRS (PDF, Word or md), the business's own papers, questions to the user and web research. Writes a business overview, glossary, main things (entities), business rules and legal rules into docs/domain/. Works without an SRS by interviewing the user. Use after /sam:init.
argument-hint: "[path to SRS, optional]"
disable-model-invocation: true
model: sonnet
effort: high
---

# Step 1: Domain knowledge

Goal: understand **how the business works** before anything is designed. This is not about what the software will do (that is step 2). It is about the business itself: its words, its things, its rules and the laws it follows.

## Before you start

1. **Check first, before reading anything else**, so that a blocked run costs little: read `docs/project.md`. If it is missing or has no `## Step Progress` table, say "sam isn't set up here yet. Run `/sam:init` first." and stop. If step 0 isn't ✅ Done, say "This step needs step 0 (Setup) to be approved first. Run `/sam:init` to finish it." and stop.
2. Read `${CLAUDE_PLUGIN_ROOT}/shared/rules.md`, `${CLAUDE_PLUGIN_ROOT}/shared/conventions.md` and `${CLAUDE_PLUGIN_ROOT}/shared/reading-documents.md`. Follow them all the way through. sam's folder is `${CLAUDE_PLUGIN_ROOT}`: where a shared file says `<sam folder>`, use this path.
3. If sam's files already exist in `docs/domain/`, this is a **re-run**: follow rules §7. The "How this file was made" table at the end of `docs/domain/overview.md` shows how far the work got; the work is finished when every row is ✅.
4. Set step 1 to 🔄 Working in `docs/project.md`.
5. Tell the user (rules §9): "⚙️ Step 1 runs on Sonnet with high effort: careful reading, the interview and research. Its reviewer runs on Sonnet too."

## 1. Find the sources

- **SRS:** find it as `reading-documents.md` explains. The user may have typed a path after the command: `$ARGUMENTS`. Save the copy and the extracted text in `docs/requirements/srs/`, write the original's path in the "SRS" row of "How this file was made", and read the **whole** document, part by part.
- **The SRS fixes a setting?** If it sets something that differs from `docs/project.md` or `docs/standards/` (a date format, the database, the devices), don't change those files. The setup wins (rules §3), so don't ask about formats: list the difference under "Please check first" in the approval summary, with the fix if the SRS is right: run `/sam:init` and choose **Change a setting**. Add a question only when the difference changes what the system does, such as which devices people use.
- **No SRS?** That's fine. Tell the user: "I didn't find an SRS, so I'll learn the business by asking you. When you get one, put it anywhere in this project folder and run `/sam:learn-domain` again, then `/sam:read-srs`." The interview (section 2) then becomes the main source.
- **The business's own papers:** the forms, receipts, registers, Excel sheets and reports it uses today (topic 7 below). Copy them into `docs/requirements/srs/samples/` (the originals stay unchanged), read them like the SRS, and use `Sample: <file>` as their Source.
- If `docs/requirements/open-questions.md` exists, read it: some answers may already be there.

**Save as you go** (rules §7). First create the files of section 4 from the templates. Then, after each part of the SRS and after each interview round, add what you found straight away, and update the "How this file was made" table in `overview.md`. What you want to ask about the SRS (a contradiction, a gap, an unclear word) goes into `open-questions.md` at once, as ⏳ Pending; the interview then asks the ones the user can answer. Until topic 1 names the people who decide, write `Client` in "Ask to"; then replace it with the right person.

## 2. Interview the user

Start from the one-line description in `docs/project.md`; don't ask it again. Tell the user the plan in one line, for example: "I'll ask about 7 short topics: the business, a normal day, the main things, the rules, today's problems, laws, and your papers."

- Ask **one topic per round**, as one AskUserQuestion call (rules §1). A topic with only one question left joins the next topic's round (at most 4 questions in a round).
- If the sources already cover a topic, ask only about its gaps: exceptions, who decides, timings, limits. Skip a topic only when nothing is left to ask.
- Give usual answers as options, for example header `Branches`: "1 branch" / "2–5 branches" / "More than 5". Include the usual answer for this kind of business, marked "(usual)": a user who doesn't know can pick it, with no extra round. Write a picked answer with Source `User`.
- **Who can answer?** In topic 1's first round, before any question about a decision, ask who decides about money, tax, law, how the new system should work, and future plans. Then:
  - The user can still tell you how things are done **today**: today's fees, fines, refunds, limits, and who approves what. Ask them.
  - Send only **decisions** to the person who decides: a new rule or a change to one, a case the business has never had, how the new system should work, tax and law, and future plans. Write those straight into `open-questions.md` with that person in "Ask to", so they can be sent together.
  - If someone else handles tax and law (their CA or lawyer), skip topic 6, and write its questions for that person.
  - When the user says "I'll find out", follow rules §1.
- **The user and the SRS disagree?** Follow the user (rules §4), and add a "Correct the SRS: <what>" line to "Notes for step 2".
- After each round, write the answers into the domain files, and update the Interview row of "How this file was made": the topics done and, for a topic split over rounds, what is left.
- Stop when the user wants to stop.

Topics, in this order:

1. **The business:** what it does, who its customers are, and how big it is (branches, staff, customers per day). Where it works: country, state, cities. How the branches work together: do they share customers, prices and stock? Does head office see everything? Who decides what on the client side (owner, accounts, operations), and who can answer questions about money, tax, law, how the new system should work, and future plans ("Who can answer?" above)? Those people go in the "Ask to" column of the questions.
2. **A normal day:** the main activities from start to end. For example: "patient arrives → registers → sees the doctor → pays → leaves".
3. **The things it deals with:** people, items, documents, money. How each is identified (a patient number, an invoice number).
4. **The rules:** what is allowed and what isn't; limits, deadlines, approvals; how fees, discounts, taxes and fines are calculated, with a real example and the rounding.
5. **Problems today:** what goes wrong or takes too long, and how the work is done now (paper, Excel, an old system).
6. **Laws and outside rules:** only what the user can know. Is the business GST-registered, under one GST number or more? Which licences or registrations does it hold? Does it report to an authority or a board? Who handles its tax and legal matters (its own CA or lawyer)? The research (section 3) finds the laws themselves.
7. **Their papers:** ask for the forms, receipts, registers, Excel sheets and reports they use today (photos are fine). They can put them anywhere in the project folder, or tell you where they are. Copy and read them (section 1). If none come now, write "None given yet" in "How this file was made" and add a 🟢 question: that counts as done.

## 3. Research (if web search is available)

- The research comes after the interview. Search the most specific things first: (1) the data-privacy law and its dates, (2) the rules for this exact kind of business, for example "<business type> rules <country> <year>", (3) the rules of its state, (4) tax. The other rows of the table below are stable: `General knowledge` is enough for them, unless the system depends on them.
- Learn the industry's usual processes and words, so you can notice what the SRS leaves out. Write what you notice as open questions, or as lines in the "Notes for step 2" table of `overview.md`.
- Find the laws that apply **where the business works and where its customers live**. Ask if you don't know: the Locale in `docs/project.md` is only the display format. In India, also ask the state or states: GST and several other laws depend on the state.
- For India, check at least the following.
  - **Data protection:** the Digital Personal Data Protection Act, 2023 and the DPDP Rules, 2025, whenever personal data is kept. The Rules come into force in phases (most duties from about May 2027; check the current dates): note which apply on the go-live date. Cover: a notice and consent, or a "legitimate use" such as employment; withdrawing consent as easily as giving it; a summary of one's data on request; correction; erasure **unless another law says keep it** (medical, tax and account records); security and breach reporting; a contact for complaints. **A child is anyone under 18.** A child's data needs verifiable consent of a parent or guardian, and no tracking, behaviour monitoring or targeted ads. The Rules exempt some schools and clinics only for some purposes: check which.
  - **GST:** ask the user only whether the business is GST-registered (topic 6). Work out what you can: customers who are people → B2C; one state → CGST + SGST, not IGST. (Most health care by clinics and hospitals, and school education, are exempt; private coaching and tuition are not.) Send the rest to the CA as one ⏳ Pending question (rules §10, rule 2), with what you found and a numbered item each: 1) regular or composition scheme, 2) which charges are taxable and at what rate, 3) e-invoicing (needed above ₹5 crore turnover since August 2023; check the current limit). Write what applies as `LR-` rows, and the tax calculation and rounding as `BR-` rows.
  - **The rules below, when they apply:**

    | When the system… | Check |
    |---|---|
    | Keeps logs or runs online (almost always) | CERT-In Directions 2022: logs kept 180 days in India, incidents reported within 6 hours, clocks synced to NIC or NPL time |
    | Sends SMS | TRAI DLT: register the sender ID and every message template; links in messages must be whitelisted |
    | Takes online payments | RBI: never store card numbers or CVV; keep only the payment gateway's payment ID |
    | Stores Aadhaar numbers | Aadhaar Act and UIDAI rules: only where a law requires it, never compulsory for a private service, show only the last 4 digits |
    | Health | State clinical-establishment rules, medical-record retention, Telemedicine Practice Guidelines 2020, ABDM if it links ABHA IDs |
    | Education | Schools and colleges: board, UGC or AICTE rules, state fee-regulation acts, the RTE 25% quota (private schools), UDISE+ and APAAR reporting. These don't cover coaching, tuition or training: search for the central and state rules for those |
    | Food, retail, e-commerce | FSSAI licence number on bills, Legal Metrology (MRP), Consumer Protection (E-Commerce) Rules 2020 |
    | Payroll or HR | PF, ESI, professional tax (state), TDS, the labour codes |
    | A government client | GIGW 3.0 (accessibility, two languages), approved cloud hosting |

- Give a link for every fact from the web, with the date you checked it: `Web: <link> (checked <date>)`. Prefer official sources: government and regulators.
- No web search? Say so in the summary, and use the Source `General knowledge` for legal items.
- Legal and tax questions go to the business's own lawyer or CA if `overview.md` names one, otherwise to `Expert (lawyer or CA)`.
- A law that probably doesn't apply stays ⏳ To check: say why in "What it means for this system", and add a 🟢 question.
- Research helps you **ask better questions**. It never overrides what the SRS or the user says about their own business. If research and the SRS disagree, add an open question.

## 4. Write the files

Use the templates in `${CLAUDE_SKILL_DIR}/templates/`. Every item has a Source (rules §4).

| File | What goes in it |
|---|---|
| `docs/domain/overview.md` | The business on one page: what it does, whom it serves, where it works, its size and how its branches share data, who decides what on the client side, the main daily processes in a few steps each, today's problems and how the work is done today. At the end: "Notes for step 2" and "How this file was made" |
| `docs/domain/glossary.md` | Every business word a new developer might not know, with a simple meaning; words that mean the same thing ("also called"); abbreviations |
| `docs/domain/entities.md` | The main things (Patient, Doctor, Appointment …): what each is, how the business identifies it, the key information it holds (in words), whether it holds personal data, how it connects to other things, and whether it moves through stages |
| `docs/domain/business-rules.md` | Each rule with an ID `BR-NN`: one testable sentence, why it exists, its type, what it applies to, and its source. Every Calculation rule also gets a worked example with real numbers, and its rounding |
| `docs/domain/legal-rules.md` | Each law or outside rule with an ID `LR-NN`: what it requires in simple words, what that means for **this** system, the entities it applies to, a source link, and the status ⏳ To check. Then the short forms of laws and government bodies |
| `docs/requirements/open-questions.md` | Every question the user couldn't answer, and everything you had to assume. Create it from `${CLAUDE_PLUGIN_ROOT}/shared/templates/open-questions.md` if it doesn't exist. Put your questions under **General**, numbered after the highest existing `Q-` ID. Raised in: `Step 1`. Write them as rules §10 says: nothing already answered, no business decision as 🟠 Assumed, and one question with numbered items for questions of the same shape. Keep the list short (rules §10, rule 6). |

Guidance:

- **Entities are business things, not database tables.** "A Patient has a name, a phone number, an age and a medical history" is right. "`patients.phone NVARCHAR(15)`" is wrong: the database is designed in step 5.
- **Business rules are testable sentences.** "A doctor can't have two appointments in the same time slot" is a business rule. "The system should be reliable" is not; it is a non-functional requirement for step 2.
- **A rule is what the business does even without software**: "every payment gets a receipt". How the software does it ("the receipt PDF is made by itself") is a feature: add it to "Notes for step 2". A rule about who may decide something ("only the Director approves special concessions") is a business rule of type Permission. Plain access to screens and features belongs to step 3.
- **Stay in this step.** Features, screens and roles belong to later steps. If you notice them, for example a wish from the interview ("reminders on WhatsApp"), don't design them here: add one line each to the "Notes for step 2" table at the end of `overview.md`. Step 2 turns each line into a feature, an NFR or a question.
- **Stages:** if an entity moves through stages, write only the stages the sources name, in their own words, with the section. Don't add a first or last stage of your own (such as "Active" or "Closed"). If the sources name only one stage, write it and "(others: step 3)"; if they name none, write "(step 3)". Step 3 designs the stages properly.
- **Glossary:** include abbreviations (OPD, GST, GRN) and ordinary words that have a special meaning in this business. "Also called" lists only other names that the sources use. Short forms of laws and government bodies (CERT-In, UDISE+) go in the "Short forms" table of `legal-rules.md` instead.
- **Links:** an entity's "Rules" line and each business rule's "Applies to" name each other (rules §2, rule 2). Legal rules name the entities they apply to too.

## 5. Self-check before showing the user

- [ ] Every business thing mentioned in the SRS, the papers or the interview is in `entities.md`. Scan the SRS once more for nouns that are business things, including the lists people choose from (such as categories) and the documents people upload or attach.
- [ ] Every entity says how it is identified (a business number, "no business number" for a record only the system uses, or a question) and whether it holds personal data.
- [ ] Every rule-like sentence in the SRS ("must", "cannot", "only", "at least", "at most", "within", "before", "after", "maximum", "minimum") is either in `business-rules.md`, or is a feature or NFR (what the system does, or how well), which step 2 records.
- [ ] Every Calculation rule has a worked example.
- [ ] Every wish or feature heard in the interview is in "Notes for step 2".
- [ ] Every business word a new developer might not know is in the glossary (short forms of laws are in `legal-rules.md`), and no word is a term or "also called" for two different things.
- [ ] Every item has a Source. Nothing assumed is written as a fact.
- [ ] Every legal rule says what it means for this system, not only what the law says.
- [ ] Everything you noticed to ask is in `open-questions.md`, and every "I'll find out" has its "Asked <date>" note.
- [ ] The questions follow rules §10: none asks what the SRS, the user or the setup already answers, no business decision (money, tax, who approves, a limit) is 🟠 Assumed, and questions of the same shape are one question with numbered items. Step 1 has about 20 ⏳ Pending at most, so that the total of all steps can stay near 40 (rule 6), or the summary says why.
- [ ] Every row of "How this file was made" is ✅, except "Review", which section 6 fills in ("None given yet" counts for the samples).
- [ ] IDs follow `conventions.md`, and existing IDs were kept.
- [ ] `check_links.py` lists no problems (rules §2, rule 2).

## 6. Review by a second agent

The maker is never the checker (rules §2, rule 4). Run this at the end of a first run and of **Check everything again**:

1. Start the reviewer with the Agent tool, `subagent_type: "sam:learn-domain-reviewer"` and `run_in_background: false`, and wait for its report (rules §9). It sees nothing of this chat, so give it in the message: the project folder, sam's folder (`${CLAUDE_PLUGIN_ROOT}`), the path of the SRS text copy (or "No SRS"), and the papers folder (or "none").
2. It returns a table of problems. Fix each real one in the files. Before you set aside a 🔴 finding, open the source yourself; for each one you don't change, keep a short reason for the summary.
3. If you changed links, run `check_links.py` again.
4. Write the result in the "Review" row of "How this file was made": `✅ <date>: N problems found, N fixed`, plus "M not changed: <why>" if any.

If the reviewer can't be started, write `✅ <date>: not reviewed (no second agent)` in the row, and say so under "Please check first".

## 7. Finish

Follow the approval protocol (rules §6). The counts line: glossary words, entities, business rules, legal rules, and open questions by status.

Next command, only after **Approve**:

- With an SRS: "Next: `/sam:read-srs` — I'll turn the SRS into modules, features and questions for the client."
- Without one: "Next: `/sam:read-srs` — I'll help you write down the requirements by asking you."
