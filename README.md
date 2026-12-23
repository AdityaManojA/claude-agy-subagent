<p align="center">
  <img src="docs/logo.svg" alt="claude-agy-subagent logo" width="120">
</p>

<h1 align="center">claude-agy-subagent</h1>

<p align="center">
  A Claude Code skill that hands jobs to the Antigravity CLI (<code>agy</code>) running headless.<br>
  Claude plans and checks. agy does the heavy lifting on your Antigravity (Gemini) quota.
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-PolyForm%20Noncommercial%201.0.0-blue" alt="License: PolyForm Noncommercial 1.0.0"></a>
  <a href="https://github.com/AdityaManojA/claude-agy-subagent/stargazers"><img src="https://img.shields.io/github/stars/AdityaManojA/claude-agy-subagent?style=flat" alt="GitHub stars"></a>
  <a href="https://github.com/AdityaManojA/claude-agy-subagent/commits/main"><img src="https://img.shields.io/github/last-commit/AdityaManojA/claude-agy-subagent" alt="Last commit"></a>
  <a href="https://github.com/AdityaManojA/claude-agy-subagent/issues"><img src="https://img.shields.io/github/issues/AdityaManojA/claude-agy-subagent" alt="Open issues"></a>
  <a href="CONTRIBUTING.md"><img src="https://img.shields.io/badge/contributions-welcome-brightgreen" alt="Contributions welcome"></a>
</p>

<p align="center">
  <a href="#install">Install</a> ·
  <a href="#use">Use</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#contributing">Contributing</a> ·
  <a href="#license">License</a>
</p>

<p align="center">
  <img src="docs/demo.gif" alt="Claude handing a job to agy, then checking the result" width="760">
</p>

<p align="center">
  <sub>A replay of a real run of the runner. The 29 s agy wait is shortened.</sub>
</p>

One skill file, one shell script, no extra dependencies.

## Install

You need:

- [Claude Code](https://code.claude.com/docs/en/overview)
- The Antigravity CLI, installed and signed in (`agy models` should list models)
- `bash` and `python` (or `python3`) on PATH. On Windows, Git Bash works.

```bash
git clone https://github.com/AdityaManojA/claude-agy-subagent
mkdir -p ~/.claude/skills
cp -r claude-agy-subagent/skills/agy ~/.claude/skills/
```

On Windows PowerShell:

```powershell
New-Item -ItemType Directory -Force $HOME\.claude\skills | Out-Null
Copy-Item -Recurse -Force claude-agy-subagent\skills\agy $HOME\.claude\skills\
```

Start a new Claude Code session afterwards so it picks up the skill.

- **Update:** run `git pull` in the clone, then copy the folder again.
- **Uninstall:** delete `~/.claude/skills/agy`.

## Use

Ask Claude in plain words, for example "use agy to review every file in src/ for unhandled errors". Or call the runner yourself:

```bash
echo "Summarise ~/notes/a.md and ~/notes/b.md in 5 bullets." | bash ~/.claude/skills/agy/scripts/agy-run.sh -d ~/notes
```

`skills/agy/SKILL.md` has the flags, the exit codes and how to write a good agy prompt.

New to this? [docs/HEADLESS_AGY_GUIDE.md](docs/HEADLESS_AGY_GUIDE.md) walks through setup, a test job, writing briefs and fixing common problems.

## How it works

1. You ask Claude for something heavy and well-defined.
2. Claude writes a self-contained prompt with exact file paths and a fixed reply shape, and pipes it to `agy-run.sh`.
3. The runner calls `agy -p ... --output-format json`, read-only unless `-w` is given, and checks the JSON for denied actions, empty answers and errors.
4. Claude gets agy's answer, or a clear failure with an exit code, then checks the files itself before reporting back.

## What the runner handles

- **Blocked runs.** A headless run that is denied a permission still reports `SUCCESS` with an empty answer. The runner exits 2 instead of passing on an empty result.
- **Quota.** The runner stops non-low jobs when the 5-hour quota window is under 20 %. Change the threshold with `AGY_MIN_5H`.
- **Timeout.** The default is 540 s, which keeps a run under Claude Code's 10-minute limit for a foreground command. Change it with `AGY_TIMEOUT`.
- **Long prompts.** The runner refuses prompts over 30,000 characters, because Windows caps the command line.
- **Read-only by default.** Writing needs `-w`. If a read outside the working folder is denied, add that folder with `-a`.

## Limits

- Headless agy cannot run shell commands: they need approval it cannot ask for. Let agy write the code, and have Claude run it.
- Headless agy cannot list folders. Give it exact file paths.

## Tested on

Windows 11 with Git Bash and agy 1.5.25, using `gemini-4-hydrogen-low` and `-medium`. Also macOS (Apple silicon, bash 3.2) with agy 1.6.3, using `gemini-4-hydrogen-low`. Linux is untested. If you run it there, please [open an issue](https://github.com/AdityaManojA/claude-agy-subagent/issues/new/choose) with the result.

## Contributing

Contributions are welcome: bug reports, test results on your OS, runner fixes, better prompt examples and doc fixes.

- Read [CONTRIBUTING.md](CONTRIBUTING.md) for the ground rules and how to open a pull request.
- Ask questions or share what you built in [Discussions](https://github.com/AdityaManojA/claude-agy-subagent/discussions).
- Report security problems privately: see [SECURITY.md](SECURITY.md).
- Everyone here follows the [Code of Conduct](CODE_OF_CONDUCT.md).

## License

[PolyForm Noncommercial 1.0.0](LICENSE). Use, change and share it freely for personal use, study, research, hobby projects, and use by non-profits, schools and public bodies. Commercial use is not allowed without permission: open an issue to ask.
