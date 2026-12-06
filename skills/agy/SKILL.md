---
name: agy
description: Hand a self-contained job to Antigravity's headless CLI (agy, Gemini) so it runs on the Antigravity quota instead of Claude's. Use for heavy, well-defined work such as multi-file reviews, bulk checks, summaries of many files, or writing code to a clear spec. Not for one-file questions or anything that needs judgement Claude should keep.
---

# agy: Antigravity as a headless sub agent

Claude stays the orchestrator. agy does the bulk work. Claude checks the result.

## Requirements

- Antigravity CLI installed and signed in: `agy --help` works, `agy models` lists models.
- `bash` and `python` on PATH (Git Bash is fine on Windows).

## Run a job

The prompt goes on stdin:

```bash
bash ~/.claude/skills/agy/scripts/agy-run.sh -d <folder> <<'PROMPT'
<the job>
PROMPT
```

| Flag | Meaning |
|---|---|
| `-d <dir>` | Folder agy works in. |
| `-a <dir>` | Adds a folder to agy's workspace. Repeat it for more folders. Reads outside `-d` can be denied without it, especially with `-w`. |
| `-w` | Writes allowed (`accept-edits`). Without it the run is read-only (`plan`). |
| `-m <model>` | Default `gemini-4-hydrogen-medium`. Use a `-low` model for quick jobs and `-high` for hard ones. `agy models` lists them. |

| Exit | Meaning | What to do |
|---|---|---|
| 0 | Answer printed, followed by `[agy: model, seconds, tokens, conversation]` | Check it |
| 1 | agy error | Read the printed error |
| 2 | Blocked (permission denied) or empty answer | Usually a file outside `-d`: add `-a`. Never retry with `--dangerously-skip-permissions`. |
| 3 | 5-hour quota under 20 % | Use a `-low` model, do it in Claude, or wait |
| 4 | Prompt over 30,000 characters | Point agy at files instead of pasting them |

Runs longer than 9 minutes: set `AGY_TIMEOUT=1500s` and run the command in the background.

## Writing the prompt

agy cannot ask questions and cannot run shell commands headless, so the prompt must hold everything it needs.

- **Give exact file paths.** agy cannot list folders headless. Name every file it should read.
- **Put context first and the task last.**
- **State the output shape**, for example `Reply with exactly: STATUS / FILES / CHECKS`.
- **Give file boundaries for write jobs**, for example `Write only src/x.js and test/x.md`.
- **Ask for a self-check** against numbered requirements, with each item marked pass or not-verifiable.

Skeleton:

```
<role>One line: who it is.</role>
<read_first>Absolute paths, one per line, with what to take from each.</read_first>
<spec>Numbered requirements.</spec>
<constraints>What it may and may not touch.</constraints>
<task>What to do now.</task>
<output_contract>The exact reply shape.</output_contract>
```

## Rules

- **agy writes, Claude runs.** Run the tests and builds yourself, then send the exact error text back to agy as a new job.
- **Treat the answer as a claim.** Read the files it wrote and check them before you report success.
- **Run at most 3 jobs at once.** The 5-hour quota window drains quickly.
- **Never use `--dangerously-skip-permissions`.**
