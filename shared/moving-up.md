# Moving one part up to a stronger model

Read this when one part of a step's work is harder than the step's setting. Decide it yourself, and move **only that part** one level up: Sonnet → Opus with high effort → Opus with xhigh effort.

## 1. When a part is hard

- It has calculations with money, tax or dates, or a legal duty.
- It is a design choice with trade-offs, such as how to keep prices that change over time.
- Many rules affect each other, the information is all there, and you can't make them fit together.
- The same mistake came back after a fix, or the reviewer found a 🔴 problem in it that you can't fix with confidence.

Unclear or missing information is **not** hard work: a stronger model can't know what the client meant, so it becomes a question.

## 2. How

Start the agent `sam:expert` (Agent tool) with the `model` and `effort` parameters of the next level, and `run_in_background: false`. Give it the project folder, sam's folder, the part (where it is and why it is hard), the files it depends on, and the format to return. It never changes files: write its result into the files yourself, give numbers where it wrote `NEW`, and check it like the rest of your work.

## 3. Limits

- At most **2 parts per run** go up without asking. For a third, ask first (AskUserQuestion, header `Model`): "<part> is hard too. Work it out on <model> with <effort> effort? It uses more of your limits." → **Yes** / **No, go on as it is**.
- Never use Fable or max effort unless the user asks for it: they can cost extra.

## 4. Tell the user

Each time, in one line, with the model the expert's answer names: "⬆️ <part>: worked out on <model>, <effort> effort, because <reason>." The approval summary then has one line: "Moved up: <N> parts (<which>)".
