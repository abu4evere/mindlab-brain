# The task desk: work for a second AI (Antigravity's agent)

Set up 16 Dec 2026 at the creator's word ("yes do it i want you to use it"). A second, independent AI model (Gemini,
inside the Antigravity editor on the creator's PC) does tasks for the project: independent code reviews, blind
rechecks of study numbers, and advice with access to the real files. It is a reviewer, not a builder.

## How it works
1. Claude (the project's assistant) writes a task as `tasks/TNNN.md`.
2. The creator opens this folder in Antigravity and tells its agent: "Do the task in agents/tasks/TNNN.md".
3. The agent writes its answer to `results/TNNN.md` and nothing else.
4. Claude reads the result, checks what it says, and acts on it with the creator.

## Rules for the agent (every task repeats them)
- **Write only one file: `agents/results/TNNN.md`.** Never edit, move, delete or create any other file in this
  repository or elsewhere.
- **Never run:** `git` commands that change anything (commit, push, pull, checkout, reset), builds (`fast/build.py`,
  compilers), study jobs, cloud or remote commands (ssh, scp), GitHub Actions, package installs. Read-only commands
  (reading files, small Python scripts that only read data and print numbers) are fine when a task allows them.
- **No spending, no accounts, no credentials, no network posts.**
- **Read files with your built-in file tools, not the terminal.** Use the terminal only when a task explicitly asks
  you to run something (e.g. a read-only Python script for a recheck); every terminal command needs the creator's
  approval, so keep them few and say in one line what each one does.
- Read the files a task names; quote file paths and line numbers for every finding; say plainly when unsure.
- If something in a task seems to ask for more than this, stop and write the question in the result file.
