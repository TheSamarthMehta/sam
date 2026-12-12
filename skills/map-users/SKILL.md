---
name: map-users
description: Step 3 of sam. Lists the user roles of the new system (who they are, which records they see, how many users and on which devices), builds the permissions table (every feature × every role), and maps every workflow: the stages each thing moves through, who makes each move, the rules, and what happens by itself, with a flow diagram. Use after /sam:read-srs.
disable-model-invocation: true
model: sonnet
effort: high
---

# Step 3: Users & workflows

Goal: decide **who may do what** in the new system, and **how each thing moves from stage to stage**, before anyone designs a screen or a table. Steps 4–8 build the screens, the database, the APIs and the tests from these files.

## Before you start

1. **Check first, before reading anything else**, so that a blocked run costs little: read `docs/project.md`. If it is missing or has no `## Step Progress` table, say "sam isn't set up here yet. Run `/sam:init` first." and stop. If step 2 isn't ✅ Done, say "This step needs step 2 (Requirements) to be approved first. Run `/sam:read-srs` to finish it." and stop.
2. Read `${CLAUDE_PLUGIN_ROOT}/shared/rules.md`, `${CLAUDE_PLUGIN_ROOT}/shared/conventions.md` and `${CLAUDE_PLUGIN_ROOT}/shared/reading-documents.md`. Follow them all the way through. sam's folder is `${CLAUDE_PLUGIN_ROOT}`: where a shared file says `<sam folder>`, use this path.
3. Read `docs/domain/` (overview, glossary, entities, business rules, legal rules) and `docs/requirements/` (modules, non-functional, open questions, SRS coverage). Use the glossary's words.
4. In the SRS text copy (`docs/requirements/srs/`), read the parts about users and roles (often "User classes", "User characteristics" or "Actors"), about access and security, and every process that moves something through stages. `srs-coverage.md` shows where they are. Don't read the rest again.
5. If sam's `docs/roles.md` already exists, this is a **re-run**: follow rules §7. Its "Done so far" line shows how far the work got. The work is finished when it says "All" and the "Review" line is ✅.
6. Set step 3 to 🔄 Working in `docs/project.md`.
7. Tell the user (rules §9): "⚙️ Step 3 runs on Sonnet with high effort: matching every feature to the roles and mapping each workflow. Its reviewer runs on Sonnet too."

**Save as you go** (rules §7). First create `docs/roles.md` from `${CLAUDE_SKILL_DIR}/templates/roles.md`. Save after each part: the roles, each interview round, the "Who sees what" table, each module's permissions table, each workflow. Then, last, update the "Done so far" line, for example "Roles · Interview · Who sees what · Permissions: ADM, BAT, FEE · Workflows: Admission". While the work goes on, `check_links.py` lists MATRIX problems for the modules not done yet: that is expected. At the end there must be none.

## 1. Roles → `docs/roles.md`

Find every role, then write the Roles table.

- **Where roles come from:** the SRS's sections about users, every "Used by" in `modules.md`, the `BR-` rules of type Permission and Approval, the people in `overview.md` (the staff, and "Who decides on the client side"), and the answers in `open-questions.md`, such as step 2's "who does what" question.
- **A role is a job in the new system**, not a person and not a department: `Accountant`, not "Mr. Shah" or "Accounts". Singular, in Title Case (`conventions.md` §4).
- **One job, one role.** The SRS may use several names for one job ("Receptionist", "Front desk", "Office staff"). If the sources show it is the same job, use one name, and add it to the glossary with the other names in "Also called". If you can't tell, it is a question.
- **Different rights, different roles.** If two people do the same job but need different rights (a "Senior Accountant" approves refunds, an "Accountant" doesn't), they are two roles.
- **People who log in are roles.** People who only get messages or appear in records (patients who get an SMS, parents, students) are not: list them under "People who don't log in". If the SRS mentions a portal or an app for them, they are roles. If it's unclear, ask (section 2).
- **The basics need a role.** Someone manages the user accounts, the settings and the master lists (`USR`, `SET`, `MST`). If the SRS doesn't say who, write the likely role with "(assumed)", and add it to the "who does what" question.
- **Users and devices:** users now, in about 3 years, and the most online at the same time, from the SRS, `overview.md` (size) and the Capacity NFR. Online at once can't be more than users now: a role with one person is 1. For people who log in by a link or an app, such as parents, estimate the number from the business's size (about 900 students → about 900 parents), marked "(assumed)", with the Source `Assumed (Q-NN)` of a 🟠 Assumed question (a numbered item of step 2's question about users and capacity, if there is one). A count is a safe guess: never put it in a ⏳ Pending question (rules §4). The totals must agree with the Capacity NFR; if they don't, it is a question. The device comes from the SRS, the Devices in `docs/project.md` and the Devices NFR.
- **Don't invent a role.** A role no source names, such as an "Auditor", becomes a question that proposes it (rules §2, rule 7).

## 2. Interview the user

Ask only what the sources leave open (rules §10, rule 1). One topic per round, as one AskUserQuestion call (rules §1). Skip a topic when nothing is left to ask.

1. **The roles:** show them, one line each ("Accountant: takes fees and prints receipts"). Ask (header `Roles`): "Are these all the roles that will log in?" → **Yes, that's all** / **Some are missing or wrong**. In the same round, ask about people for whom it's unclear whether they log in, for example "Will parents log in (an app or a website), or only get messages?"
2. **How many users:** for each role whose numbers aren't in the sources: users now, in about 3 years, and the most online at the same time (header `Users`). Give ranges as options, the usual one for this size of business first, for example "1–2" / "3–5" / "6–10".
3. **Who does what:** the questions about who does or may do something: step 2's "who does it" guesses (🟠 Assumed), the ⏳ Pending ones about approvals, money, deleting and seeing records, and the checks of section 3. Offer them as `read-srs` does, saying whom each is for (rules §10, rule 8): the user may know some answers for others. Ask a list of guesses as a whole first (rules §10, rule 5), and stop when the user says.
4. **Stages:** for each entity whose stages the sources don't give ("(step 3)" or "others: step 3" in `entities.md`), propose the usual stages for this kind of business, marked "(usual)", and ask (header `Stages`): **Yes, these stages** / **Change them**. Stage names nobody confirmed stay "(assumed)": put them in one question, a numbered item per workflow (rules §10, rule 3).

- The user can tell you **who does the work today**. A decision about who **may** do something in the new system, especially money, approvals, deleting and seeing other people's records, goes to the person who decides (rules §10, rule 2; "Who decides on the client side" in `overview.md`).
- After each round, write the answers into `docs/roles.md` and `open-questions.md`, then update "Done so far".

## 3. Who sees what, and permissions → `docs/roles.md`

**Who sees what** comes first: one row per kind of record that people look up or open, by its entity name in `entities.md`, and one column per role. Leave out the short lists to choose from (such as `Course` or `PaymentMode`): every role may see them. In each cell: `All`, `Own <what>` (`Own batches`, `Own child`, `Own entries`), `—` (none), or `?` (not decided: its question is in Source). A cell needs a source, or the role clearly needs it for its main work: then write "(assumed)" and add it to the "who does it" question. Seeing records outside the role's own work (a teacher seeing other batches, a parent seeing other children, anyone but the accounts staff seeing fee records) is a decision: write `?` and ask (rules §10, rule 2).

**Permissions:** one table per module, in the order of `modules.md`, and one column per role. Every feature gets a row, also the ones only the system does (all —, Scope `System`). Write the feature's ID and its short name in the first cell: `F-FEE-03 Take a fee payment`.

- **✅** may do it · **—** may not · **?** not decided: its Source says `(not decided: Q-NN)`, the ⏳ Pending question that decides it.
- **Only what the work needs.** A ✅ needs a source (the SRS, a `BR-` rule, the user, an answered question), or the role clearly needs it for its main work: then write ✅ (assumed), with the Source `Assumed (Q-NN)`, and add the row as a numbered item to the 🟠 Assumed "who does it" question (step 2's, if there is one: rules §10, rule 3).
- **Money, approvals, deleting, and seeing what a role's row in "Who sees what" doesn't cover are decisions** (rules §10, rule 2). Money includes the settings that change it: fee amounts, tax rates, the payment gateway. Deleting includes erasing personal data. Never give them a ✅ on a guess: write ?, with the Source `(not decided: Q-NN)`, and add the row as a numbered item to one ⏳ Pending "who may" question for the person who decides.
- **When the SRS disagrees with itself** about who does or sees something, for example its user summary says the owner sees "all reports" but its list of reports leaves the owner out of some: don't pick one. Write ? and add a question that quotes both places (rules §4).
- **Follow every `BR-` rule of type Permission or Approval exactly.** "Only the Director approves special concessions" → only the Director has ✅ on that feature.
- **Separation of duties** (for money and approvals): the role that asks for something shouldn't be the only one that approves it, and the role that takes money shouldn't be the only one that can cancel or refund it, unless a source says so. When the table breaks this, add the case as a numbered item to one question for the person who decides about money (rules §10, rule 3).
- **Scope:** a feature that shows records (a list, a report, a dashboard) follows each role's row in "Who sees what". If a role sees less or more here, write it in Scope.
- **One feature, two jobs:** when one feature covers two jobs that need different roles, such as recommending and approving, add a feature for the second job to its module in `modules.md` (with its Source, and the module's new feature count), narrow the first one's name to its own job, and give each its own row (rules §7, "Left for step 3").
- **Used by:** when a module's table is done, set each of its features' "Used by" in `modules.md` to the roles with a ✅, by name and separated by commas (never "All users" or "All staff"), plus `System` if the system also does it by itself. Keep "(assumed)" after a role whose ✅ is assumed. A feature with a ? lists only its ✅ roles; one with no ✅ at all gets `—`. Set the module's "Main users" in the Modules table to the roles that use it most. Step 2 left these for step 3 (rules §7), so this doesn't reopen step 2.

## 4. Workflows → `docs/workflows/`

A workflow for **every entity that moves through stages**: the entities with stages in `entities.md`, and anything else that clearly does, such as a request that is approved, a payment that can be refunded or an order that is delivered. Entities that are only added, changed or deactivated get no workflow, even when `entities.md` gives them the stages Active and Inactive: list them in the index, and say who may switch them off, and whether they can be switched on again, in the permissions table or a question.

Create `docs/workflows/_index.md` from `${CLAUDE_SKILL_DIR}/templates/workflows-index.md`, and one file per entity from `${CLAUDE_SKILL_DIR}/templates/workflow.md`, named after the entity in lower case with hyphens: `FeePayment` → `fee-payment.md`.

- **Stages:** the stages the sources name, in their words, each with its Source. A stage the sources don't name: propose it in section 2; if nobody confirms it, write it with "(assumed)" and its question. Mark the final stages.
- **Moves:** every move from one stage to another, and the first one (from `(start)`). For each: what happens, **who** makes it (a role, or `System` for a timer or another event), the **feature** that does it, the **rules** that must hold, and what **happens by itself** (messages, records made or changed).
- **The move's role must have ✅ for its feature** in the permissions table. A move the sources describe that has no feature: add the feature to its module in `modules.md` (Source: the SRS place), and give it a row in the permissions table. If who makes it isn't decided, its Who is `(not decided: Q-NN)` and its row has ?. When one role is decided and others aren't, name only the ✅ role and put the rest in brackets: `Academic Coordinator (others not decided: Q-NN)`. Outside the brackets, a Who has only role names: `check_links.py` reads every other word there as a role. A move no source describes, such as reopening a closed record, is a question, not a new feature (rules §2, rule 7).
- **Not decided:** a move or a stage that depends on a business decision still ⏳ Pending, such as what happens when a payment fails (rules §10, rule 2), goes under "Not decided" with its question, not into the Moves table or the diagram. The difference: when the sources describe the move and only **who** makes it is open, it is in the Moves table with its Who `(not decided: Q-NN)`; when **whether** it happens or **what** it does is open, it goes under "Not decided". Don't draw the usual answer as if it were decided.
- **Every stage can be reached** from the start, and every stage that isn't final has a way out. A stage nobody can leave is a dead end: ask.
- **The way back:** for each stage, can it be cancelled, undone, reopened or corrected, and by whom? Where the sources don't say, ask: one question per workflow, a numbered item per stage. Write what must never happen under "Not allowed", with its rule or question.
- **Time:** a move made by `System` needs the `BR-` rule that gives its time ("after 2 hours", "on the 10th"), whatever that rule's type. No rule: ask.
- **Diagram:** a Mermaid `stateDiagram-v2` with exactly the moves of the Moves table: `From --> To: <what happens> (<who>)`. A stage name with spaces gets a short name: `state "Partly Paid" as PartlyPaid`.
- **Stages line:** in `entities.md`, set the entity's Stages line to `see docs/workflows/<file>.md`. Step 1 left the stages for step 3 (rules §7), so this doesn't reopen step 1.
- Fill in the index: one row per workflow, with its counts.
- A workflow with money (payments, refunds, credit notes), or with rules that won't fit together, is hard work: you may move it up (rules §9).

## 5. Self-check before showing the user

- [ ] Every role comes from a source, or is "(assumed)" with a question. No job has two role names, and `System` isn't a role.
- [ ] Every role has users now, in 3 years, online at once and a device, or a question. The totals agree with the Capacity NFR, or there is a question.
- [ ] "Who sees what" has a row for every record people look up, and every cell has a source, "(assumed)" with its question, or ?.
- [ ] Every feature in `modules.md` that isn't removed has one row in the permissions tables, and its "Used by" names exactly its ✅ roles.
- [ ] Every `BR-` rule of type Permission or Approval is followed. No money, approval, delete or "see others' records" permission is a guess: each has a source, or a ? with its question. Where the SRS disagrees with itself, there is a ? and a question.
- [ ] The separation-of-duties checks are done, and each case that breaks them is in a question.
- [ ] Every entity with stages has a workflow file, except those only switched on and off. Every stage can be reached, and every stage that isn't final has a way out. Every move has who, a feature, its rules and what happens by itself. Every `System` move has its timing rule. Each diagram matches its Moves table. Moves that wait for a ⏳ Pending decision are under "Not decided", not in the diagram.
- [ ] Every move's role has ✅ for the move's feature.
- [ ] The questions follow rules §10: new items went into open questions of the same shape, an open decision says `(not decided: Q-NN)` and never `Assumed (Q-NN)`, and there are about 40 ⏳ Pending at most in all (rule 6), or the summary says why.
- [ ] Every earlier file this step changed has a Change History row (`Step 3`) that names what changed: features added or split, "Used by", "Main users", Stages lines, questions.
- [ ] `check_links.py` lists no problems (rules §2, rule 2).
- [ ] "Done so far" says "All".

## 6. Review by a second agent

The maker is never the checker (rules §2, rule 4). Run this at the end of a first run and of **Check everything again**:

1. Start the reviewer with the Agent tool, `subagent_type: "sam:map-users-reviewer"` and `run_in_background: false`, and wait for its report (rules §9). It sees nothing of this chat, so give it in the message: the project folder, sam's folder (`${CLAUDE_PLUGIN_ROOT}`), and the path of the SRS text copy (or "No SRS").
2. It returns a table of problems. Fix each real one in the files. Before you set aside a 🔴 finding, check its source yourself; for each one you don't change, keep a short reason for the summary.
3. If you changed links or permissions, run `check_links.py` again.
4. Write the result in the "Review" line at the top of `docs/roles.md`: `✅ <date>: N problems found, N fixed`, plus "M not changed: <why>" if any.

If the reviewer can't be started, write `✅ <date>: not reviewed (no second agent)` in that line, and say so under "Please check first".

## 7. Finish

Follow the approval protocol (rules §6). The counts line: roles; users now, in 3 years and online at once; permission rows and "Who sees what" cells with a ?; workflows, stages and moves; and questions by status and priority. Among the other points, name the roles, and the permissions that are still ?.

The step can be approved while questions are still open: a ? stays in the table, and later steps point to its question. Say this when you ask for approval.

Next command, only after **Approve**: "Next: `/sam:list-screens` — I'll list the screens each role needs, one file per screen, from the features, the permissions and the workflows."
