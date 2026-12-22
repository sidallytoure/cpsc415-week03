# Project conventions

<!-- The agent reads this at the start of every session. Keep it short and current.
     Graded: does it reflect how the team actually works? -->

## What this repository is
One paragraph. Link to the current `spec.md`.

## Commands
```
# build
# test
# run
# lint
```

## Conventions
Team conventions from our team exercise (team: Kuany Kuany, Jeevan Gowda Kumaraswamy, Abdel-Rhamane Sidally Toure):
- Language: Python 3.12+, standard library only for this lab.
- Default model: through OpenRouter, key only from `OPENROUTER_API_KEY`. This individual lab uses free `:free` models because my account has no credits.
- File names: lowercase with underscores (`classify.py`, `eval.py`, `cases.json`); tests, if any, are `test_<module>.py`.
- Stage files by name when committing; never `git commit -am`.

## Working rules

For an introductory lab, follow its explicitly assigned stages; the full chain below applies to major projects. Week 1 uses its own minimal repository.

- Write or update `intent/` and `spec.md` before code. Get `plan.md` approved before implementing.
- One feature per branch and pull request. Never push to `main` directly.
- Never commit `.env` or `.claude/settings.local.json`.
- This is the Week 3 introductory lab. Stages assigned: intent and spec.
  No plan.md, no branches or pull requests. Commit to main.
- Standard library only, except that Java may add one JSON library jar.

## Common mistakes
Things the agent got wrong before and must not repeat. Add to this list as they happen.
