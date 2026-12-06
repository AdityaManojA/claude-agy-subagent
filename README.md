# claude-agy-subagent

A Claude Code skill that lets Claude hand jobs to Antigravity's headless CLI (`agy`). The work runs on your Antigravity (Gemini) quota, and Claude checks the result.

Claude plans and checks. agy does the heavy lifting. One skill file, one shell script, no extra dependencies.

![Claude handing a job to agy, then checking the result](docs/demo.gif)

<sub>A replay of a real run of the runner. The 29 s agy wait is shortened.</sub>

[Install](#install) · [Use](#use) · [Contributing](#contributing) · [License](#license)

## Install

```bash
git clone https://github.com/AdityaManojA/claude-agy-subagent
mkdir -p ~/.claude/skills
cp -r claude-agy-subagent/skills/agy ~/.claude/skills/
```

On Windows PowerShell:

```powershell
Copy-Item -Recurse claude-agy-subagent\skills\agy $HOME\.claude\skills\
```

You need the Antigravity CLI installed and signed in (`agy models` should list models), plus `bash` and `python` on PATH. On Windows, Git Bash works.

## Use

Ask Claude in plain words, for example "use agy to review every file in src/ for unhandled errors". Or call the runner yourself:

```bash
echo "Summarise D:/notes/a.md and D:/notes/b.md in 5 bullets." | bash ~/.claude/skills/agy/scripts/agy-run.sh -d D:/notes
```

`skills/agy/SKILL.md` has the flags, the exit codes and how to write a good agy prompt.

## What the runner handles

- **Blocked runs.** A headless run that is denied a permission still reports `SUCCESS` with an empty answer. The runner exits 2 instead of passing on an empty result.
- **Quota.** The runner stops non-low jobs when the 5-hour quota window is under 20 %. Change the threshold with `AGY_MIN_5H`.
- **Timeout.** The default is 540 s, which keeps a run under Claude Code's 10-minute limit for a foreground command. Change it with `AGY_TIMEOUT`.
- **Long prompts.** The runner refuses prompts over 30,000 characters, because Windows caps the command line.
- **Read-only by default.** Writing needs `-w`. If a read outside the working folder is denied, add that folder with `-a`.

## Limits

- Headless agy cannot run shell commands: they need approval it cannot ask for. Let agy write the code, and have Claude run it.
- Headless agy cannot list folders. Give it exact file paths.

## Contributing

Contributions are welcome: bug reports, test results on your OS, runner fixes, better prompt examples and doc fixes.

- Read [CONTRIBUTING.md](CONTRIBUTING.md) for the ground rules and how to open a pull request.
- Ask questions or share what you built in [Discussions](https://github.com/AdityaManojA/claude-agy-subagent/discussions).
- Report security problems privately: see [SECURITY.md](SECURITY.md).
- Everyone here follows the [Code of Conduct](CODE_OF_CONDUCT.md).

## License

[PolyForm Noncommercial 1.0.0](LICENSE). Use, change and share it freely for personal use, study, research, hobby projects, and use by non-profits, schools and public bodies. Commercial use is not allowed without permission: open an issue to ask.
