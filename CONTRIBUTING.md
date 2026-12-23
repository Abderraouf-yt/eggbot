# Contributing

Eggbot is small on purpose — keep changes small too.

## Workflow

1. Branch from `main`: `feat/<name>`, `fix/<name>`, `docs/<name>`, `chore/<name>`.
2. Commit in Conventional Commits (`feat:`, `fix:`, `docs:`, `ci:`, `chore:`).
3. Open a PR. CI (`test`) must pass.
4. Squash-merge; the branch is deleted.

`main` is protected: a PR and a green `test` check are required.

## Local checks

```sh
python3 scripts/eggbot_validate.py eggbot   # PASS
sh tests/smoke.sh                           # SMOKE PASS
```

## Rules of the house

- `SKILL.md` ≤ 500 lines — depth goes to `references/`.
- Every skill Eggbot forges states its four fields, in order: **One job · Anti-jobs · Voice · Wake** (see `references/DESIGN-RUBRIC.md`).
- No secrets in any file — reference environment variables by name.
- After a meaningful change update the nearest `AGENTS.md` (DOX contract, see `AGENTS.md`).
- Scripts never overwrite or delete existing skills.
