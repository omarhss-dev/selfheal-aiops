# Contributing

Even as a solo project, every change follows the same process a team would use.

## Flow

1. **Issue** — create one from a template (context, acceptance criteria, labels `type:*` and `area:*`, a milestone).
2. **Branch** from `develop`, named `<type>/<issue-number>-<short-slug>`:
   `feature/16-cooldown-lock`, `fix/11-iam-wildcards`, `chore/5-ci-skeleton`.
3. **Commit** using [Conventional Commits](https://www.conventionalcommits.org/): one commit = one idea.
   `feat(agent): add cooldown lock with expiry check`
   Types: `feat`, `fix`, `chore`, `ci`, `docs`, `test`, `refactor`, `perf`, `security`.
4. **Pull request** to `develop` using the PR template. Put `Closes #<n>` in the description. CI must be green.
5. **Squash merge**: one clean commit per issue on `develop`; the branch is deleted.
6. **Release**: PR `develop` → `main` (merge commit), then tag `vX.Y.Z` and publish release notes.

Never push directly to `develop` or `main`.

## Branch protection

| Branch | Rules |
| --- | --- |
| `main` | PR required, required status checks, up-to-date branch, linear history, no force push, manual approval for `prod` deploy |
| `develop` | PR required, required status checks, no force push |

Required approvals are set to 0 (a sole contributor cannot approve their own PR); rigor comes from automated checks and the self-review checklist in the PR template.

## Local setup

```bash
pre-commit install   # ruff, gitleaks, terraform fmt
make check           # lint, types, tests
```

## Rules of thumb

- No real values committed: use `example.tfvars`, never `*.tfvars`.
- No secrets, no AWS keys. CI authenticates with OIDC.
- Every architecture decision gets a short ADR in `docs/adr/`.
- Tests accompany every behaviour change.
