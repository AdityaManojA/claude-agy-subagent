# Use Claude Code with headless agy

This guide sets up Claude Code so it can hand big jobs to `agy`, Google's Antigravity CLI. Claude plans the work, writes the brief and checks the result. agy does the heavy reading and writing on your own Antigravity (Gemini) quota, so less of your Claude quota is used.

"Headless" means agy runs without its chat screen. Claude starts it with one command, it does one job, prints its answer and exits.

You need your own Claude Code and your own Google account with Antigravity. Nothing is shared with the person who sent you this.

## How it works

```
You ──ask──> Claude Code ──brief──> agy-run.sh ──> agy -p "..." (Gemini)
                  ^                                      │
                  │                               reads and writes files
                  │                                      │
                  └── checks files, runs tests <── JSON answer
```

1. You ask Claude for something in plain words.
2. Claude writes a brief: which files to read, what to build, which files agy may write, and how to reply.
3. A small script, `agy-run.sh`, passes the brief to agy and waits.
4. agy reads and writes the files, then returns its answer as JSON.
5. The script turns that into a plain answer, or an error code if agy was blocked or returned nothing.
6. Claude opens the files, runs the code or tests, and sends agy a short fix job if something is wrong.

The rule that makes this work: **agy writes, Claude runs and checks.** Headless agy can't run shell commands, because they need an approval that nobody is there to give. It also can't ask you questions, so the brief has to contain everything.

## Set it up (about 10 minutes)

### 1. Install agy

macOS or Linux:

```bash
curl -fsSL https://antigravity.google/cli/install.sh | bash
```

On Windows, follow the [official install page](https://antigravity.google/docs/cli/install). You also need Git Bash and Python.

Open a new terminal and check it:

```bash
agy --version
```

If it says "command not found", agy is probably at `~/.local/bin/agy` and that folder isn't on your PATH yet. On a Mac:

```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc && source ~/.zshrc
```

### 2. Sign in once

Do this yourself, in a normal terminal, before Claude uses agy:

```bash
agy
```

Open the Google link it prints and approve the sign-in. If you get a code, paste it into agy's own prompt. Don't paste it into the shell after agy has closed, and don't paste it into Claude. Then quit agy with Ctrl+C.

Check that it worked:

```bash
agy models
```

You should see a list with names like `gemini-4-hydrogen-low`, `-medium` and `-high`.

### 3. Add the agy skill to Claude Code

The skill tells Claude how to brief agy, and includes the runner script.

```bash
git clone https://github.com/AdityaManojA/claude-agy-subagent
mkdir -p ~/.claude/skills
cp -r claude-agy-subagent/skills/agy ~/.claude/skills/
```

The scripts need Python. On a Mac, if `python3 --version` fails, run `xcode-select --install`.

To update later, run `git pull` in the `claude-agy-subagent` folder and copy the skill again.

### 4. Test it

```bash
mkdir -p ~/agy-test && echo "The cat is called Biscuit." > ~/agy-test/a.md
echo "Read $HOME/agy-test/a.md and reply with only the cat's name." | bash ~/.claude/skills/agy/scripts/agy-run.sh -m gemini-4-hydrogen-low -d ~/agy-test
```

You should see something like this:

```
Biscuit

[agy: gemini-4-hydrogen-low, 5s, 15016 tokens, conversation 4dd40865-...]
```

### 5. Use it from Claude

Start a **new** Claude Code session so it picks up the skill, then ask in plain words:

> Use agy to review every file in src/ for unhandled errors. Check its findings yourself before you tell me.

> Use agy to build the settings page described in SPEC.md. You write the brief, then run the tests and send agy any fixes.

Claude may ask your permission to run the script. That's normal.

## What Claude actually runs

Without the script, a headless job is one command:

```bash
agy -p "Read /full/path/notes.md and summarise it in 5 bullets." \
  --model gemini-4-hydrogen-medium \
  --mode plan \
  --output-format json \
  --print-timeout 540s \
  --disable-slash-commands
```

| Part | What it does |
|---|---|
| `-p "..."` | Runs one prompt and exits. This is what makes it headless. |
| `--model` | Picks the model. The ending (`-low`, `-medium`, `-high`) sets how hard it thinks. |
| `--mode plan` | Read-only. |
| `--mode accept-edits` | Lets agy create and edit files. |
| `--add-dir <folder>` | Lets agy use a folder outside the one it was started in. |
| `--output-format json` | Returns the answer, status and token count in a form a script can check. |
| `--print-timeout` | Stops the job after this long. |

Why use the script instead: a job that was blocked can still report `SUCCESS` with an empty answer. The script catches that. It also checks your quota before it starts.

### Script options

| Option | Meaning |
|---|---|
| `-d <folder>` | Folder agy works in |
| `-a <folder>` | Another folder agy may use (repeat for more) |
| `-w` | Allow agy to write files. Without it, the job is read-only. |
| `-m <model>` | Default is `gemini-4-hydrogen-medium` |

### Exit codes

| Code | Meaning | What to do |
|---|---|---|
| 0 | agy answered | Still check the answer |
| 1 | agy error | Read the message |
| 2 | Blocked, or an empty answer | Usually a file outside `-d`. Add its folder with `-a`. |
| 3 | Less than 20% of the 5-hour quota left | Use a `-low` model or wait |
| 4 | Brief over 30,000 characters | Point agy at files instead of pasting them in |

Code 0 only means agy replied. If it couldn't do something, it may say so in the reply and still exit with 0, so Claude has to read the answer.

### Long jobs

The script stops a job after 9 minutes. For bigger builds, raise the limit and have Claude run it in the background:

```bash
AGY_TIMEOUT=1500s bash ~/.claude/skills/agy/scripts/agy-run.sh -d /full/path/project -w -m gemini-4-hydrogen-high < brief.md
```

## Write a good brief

Most bad results come from a vague brief. Claude writes these for you, but this is what a good one looks like:

```
<role>
You maintain the web app in /full/path/project. Add a CSV export to the reports page.
</role>

<read_first>
1. /full/path/project/src/reports/page.js (the page to change)
2. /full/path/project/src/reports/export-pdf.js (copy this file's style)
</read_first>

<spec>
1. Add an "Export CSV" button next to "Export PDF".
2. Export the rows currently shown, with the active filters applied.
3. Escape commas, quotes and line breaks.
</spec>

<constraints>
Write only src/reports/page.js and src/reports/export-csv.js.
You cannot run shell commands or list folders. Use only the paths given here.
</constraints>

<output_contract>
Reply with exactly:
STATUS: done or blocked
FILES: each file you changed
CHECKS: each spec number, marked pass or not-verifiable
</output_contract>
```

- **Use full file paths.** Headless agy can't be relied on to browse folders.
- **Name an existing file to copy.** "Match the style of X" works better than describing the style.
- **List the only files it may write.** This keeps it away from your other work.
- **Ask for a fixed reply.** It's easier for Claude to check.
- **Split big work.** Build one part, check it, then send the next.

## Run several jobs in a row

Each new agy job reloads about 12,000 to 22,000 tokens of fixed context. The chain script keeps one agy process open, so later jobs reuse most of it. In a small test, the first job cost 15,028 tokens and the second 4,471.

```bash
python3 -I ~/.claude/skills/agy/scripts/agy-chain.py --id fixes -d /full/path/project -w -m low --gate "npm test" --retries 2 job1.md job2.md
```

- Put each brief in its own `.md` file, between two lines that contain only three backticks.
- `--gate` is a command that runs on your computer after each job. If it fails, the last 40 lines of its output go back to agy to fix, up to `--retries` times.

## A real example

We used this to make a 51-second animated video:

| Step | Who | Result |
|---|---|---|
| Script and two briefs | Claude | Files to read, numbered requirements, allowed files |
| Job 1: build the 3D set | agy | About 1,650 lines of code in 6.5 minutes |
| Check | Claude | Rendered test frames, and the render crashed on one wrong name. Claude fixed it. |
| Job 2: write the film | agy | 24 timed shots in about 6 minutes |
| Check | Claude | Looked at a frame from every shot and fixed five of them |
| Sound, final render, publishing | Claude | Finished video |

agy reported job 1 as done even though it crashed when run. It had said it couldn't test the code, which is why the checking step matters.

These were large jobs, at roughly 520,000 and 596,000 tokens. Small ones are around 15,000.

## Stay safe

- **Never use `--dangerously-skip-permissions`.** It lets agy run anything on your computer without asking.
- **Keep jobs read-only unless they need to write.** Add `-w` only for those.
- **Commit your work to git before a write job**, so you can see and undo what agy changed.
- **Keep passwords, keys and private data out of briefs and the files agy reads.** Their contents go to Google.
- **Let Claude do the risky steps**, such as deleting, pushing and publishing, and have it ask you first.

## Quota

agy has a 5-hour limit and a weekly limit, shared by all the Gemini models listed above. Check both with:

```bash
agy usage
```

- Use `-low` for small fixes and summaries, `-medium` for work across several files, and `-high` only for hard builds.
- Run at most three jobs at once.
- Name exact files and line ranges. Browsing around is what costs the most.

## Fix common problems

| Problem | Fix |
|---|---|
| `agy: command not found` | Open a new terminal, or add `~/.local/bin` to your PATH (step 1) |
| "Authentication required" | Run `agy` in a normal terminal and sign in (step 2) |
| `extra[@]: unbound variable` or `python: command not found` | You have an old copy of the skill. Update it (step 3). |
| "could not read quota, running anyway" | Only a warning. The job still runs, but without the quota check. |
| Exit code 2 | Add the folder agy needs with `-a` |
| Job stops at 9 minutes | Set `AGY_TIMEOUT=1500s` and run it in the background |
| Claude doesn't use agy | Start a new Claude Code session, and say "use agy" |

## Let Claude do the setup

You can also give this file to Claude Code and paste this:

> Read HEADLESS_AGY_GUIDE.md and set this up on my computer. Check what's already installed first. Ask me before you install anything. When agy needs a sign-in, stop and let me do it myself. Finish by running the Biscuit test and showing me the output.

## Links

- Skill and scripts: https://github.com/AdityaManojA/claude-agy-subagent (free for noncommercial use, PolyForm Noncommercial 1.0.0)
- agy install and sign-in: https://antigravity.google/docs/cli/install
- Claude Code: https://code.claude.com/docs/en/overview

Tested on an Apple silicon Mac with agy 1.6.3 on 23 December 2026: read-only jobs, write jobs and the chain script. The scripts were first built and tested on Windows 11 with agy 1.5.25. Linux is untested.
