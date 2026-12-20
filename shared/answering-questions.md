# Applying answers to open questions

Read this when answers to open questions came in. They come in two ways:

- **In the file:** a question in `docs/requirements/open-questions.md` set to ✅ Answered, whose Answer has no "→ applied" note yet.
- **Typed after the command:** `/sam:init Q-03: (b)`; item by item for a question with numbered items, `Q-08: 1 (a) · 2 (c)`; for a list of our guesses, `Q-09: all right except 4 Owner`. Write each into its question's Answer first, and set it ✅ Answered. An answer given for another person says who gave it: `The office manager, for the Owner: (a)`.

An answer needs only the files it touches: don't read the SRS again, interview again or repeat the research.

## 1. Apply each answer

Take each ✅ Answered question without "→ applied" whose Related items belong to this step or an earlier one:

1. Update those items. Replace the "(assumed)" or `(not decided: Q-NN)` text, and set their Source to the question's ID (`Q-07`).
2. End the Answer with "→ applied to <IDs> on <date>".
3. Name any later step, already ✅ Done, that uses those items. A built screen whose spec the answer changed becomes ✏️ Spec changed.
4. An answer is the client's decision, so you may apply it to an earlier step's file without reopening that step. Name it in the approval summary.

## 2. Only some items answered

Apply the answered items. Move the rest into a new question (the next free ID, in the same section, with the same "Ask to" and status), set this one ✅ Answered, and add "the rest moved to Q-NN" after its "→ applied" note.

## 3. Then

Show what changed in a few lines, and ask for approval again (`rules.md` §9).
