# Contributing

Thanks for helping. This project is small on purpose: one skill, one runner script, plain docs. Contributions that keep it that way are the easiest to merge.

## Good first contributions

- **Test reports.** Run the skill on your OS (macOS, Linux, Windows) and your agy version, and open an issue with what worked and what didn't.
- **Fixes to the runner.** Bugs, portability problems, clearer error messages.
- **Better prompts.** Examples in `SKILL.md` that made agy do a job well.
- **Doc fixes.** Anything that was unclear when you set it up.

Please open an issue before starting a large change, so we can agree on the approach first.

## Ground rules

- **Keep it plain.** No new dependencies beyond `bash`, `python` and `agy`. No frameworks, no build step.
- **Safety first.** Never add `--dangerously-skip-permissions` or anything that widens agy's permissions without being asked. Read-only stays the default.
- **Show what you tested.** Say which OS, agy version (`agy --version`) and model you ran, and paste the runner's output.
- **One change per pull request.** Small PRs get reviewed faster.
- **No secrets in issues or PRs.** Remove tokens, account emails and private paths from any output you paste.
- **Be kind.** Everyone here follows the [Code of Conduct](CODE_OF_CONDUCT.md).

## How to submit a change

1. Fork the repo and create a branch: `git checkout -b fix/short-name`.
2. Make your change. If you touched the runner, check that `bash -n skills/agy/scripts/agy-run.sh` passes, then run one real agy job with it.
3. Commit with a short message that says what changed, for example `runner: find agy on macOS`.
4. Open a pull request and fill in the template.

## Licence of contributions

This project uses the [PolyForm Noncommercial License 1.0.0](LICENSE). When you submit a contribution, you agree that it is licensed under the same terms and that you have the right to submit it.
