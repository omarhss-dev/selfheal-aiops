# Backlog M0 → M5

Working name: `selfheal-aiops` (rename before creating the repo if you prefer; see decisions at the end of the cadrage doc).

## 0. Create the repository (once)

1. On GitHub: new **empty** repository (no README, no license, no .gitignore), private at first.
2. Locally:

```bash
git init -b main
# copy the files of this folder here
git add . && git commit -m "chore: initial repository skeleton"
git remote add origin git@github.com:<you>/selfheal-aiops.git
git push -u origin main
git switch -c develop && git push -u origin develop
```

3. Replace `YOUR_GITHUB_USERNAME` in `.github/CODEOWNERS`.
4. Set `develop` as the default branch (Settings → Branches).
5. Labels and milestones:

```bash
for l in type:feature type:bug type:chore area:infra area:agent area:ci area:cd area:docs security llm reliability cost dashboard release; do gh label create "$l" --force; done
for m in "M0 Foundations" "M1 CI" "M2 Base infrastructure" "M3 Agent" "M4 CD" "M5 Hardening and docs"; do gh api repos/:owner/:repo/milestones -f title="$m"; done
```

The first commit on `main` is the only direct push. After issue #3 (branch protection), everything goes through PRs.

---

## M0 — Foundations

**#1 Repository basics** (`type:chore`)
- README, license, `.gitignore`, CONTRIBUTING, SECURITY in place.
- Done when: files merged via PR, README claims only what exists.

**#2 Issue/PR templates, labels, milestones, CODEOWNERS** (`type:chore`)
- Templates visible in the "New issue" menu; labels and milestones created.

**#3 Branch protection for `main` and `develop`** (`type:chore`)
- PR required, no force push, linear history on `main`. Status checks added once M1 exists.

**#4 Pre-commit hooks** (`type:chore`)
- `ruff`, `gitleaks`, `terraform fmt`. Done when a commit with a fake secret is blocked.

## M1 — CI

**#5 Python quality workflow** (`area:ci`) — `ruff`, `mypy`, `pytest` + `moto`, coverage threshold.
**#6 Terraform quality workflow** (`area:ci`) — `fmt -check`, `validate`, `tflint`.
**#7 Security workflow** (`area:ci`, `security`) — `gitleaks`, `trivy config`, `trivy fs` (fail on HIGH/CRITICAL), `bandit`, `pip-audit`.
**#8 PR hygiene** (`area:ci`) — Conventional Commit PR title check, forbidden-terms `grep`.

## M2 — Base infrastructure

**#9 Bootstrap module** (`area:infra`, `security`) — encrypted state bucket with locking, GitHub OIDC provider and roles (`plan` read-only, `deploy` restricted by `sub`).
**#10 VPC module** (`area:infra`) — public/private subnets, NAT.
**#11 Least-privilege IAM module** (`area:infra`, `security`) — explicit ARNs, tag conditions; `trivy config` clean.
**#12 Launch Template + ASG + ALB** (`area:infra`) — demo app as non-root user, private instances, SG only from ALB, IMDSv2.
**#13 SNS + CloudWatch alarms** (`area:infra`) — 3 alarms (`cpu-high`, `service-down`, `high-error-rate`) to the alarm topic.
**#14 DynamoDB + SSM + automation role** (`area:infra`) — cooldown and history tables; runbooks `restart-service`, `scale-out`, `rollback`; automation role assumable only by SSM.

## M3 — Agent

**#15 SNS event parsing** (`area:agent`) — unit tests on real alarm payloads.
**#16 Cooldown lock** (`area:agent`, `type:bug`) — simple key, explicit expiry check, conditional write; a test that proves the composite-key flaw.
**#17 Context collector** (`area:agent`) — logs, CPU/ALB metrics, instance state.
**#18 Bedrock client + schema** (`area:agent`, `llm`) — JSON output validated; unknown category rejected; failure → `no_action`.
**#19 Allowlist per alarm + confidence threshold** (`area:agent`, `security`).
**#20 Remediation via SSM** (`area:agent`, `security`) — Lambda only calls `StartAutomationExecution` on the 3 documents and waits for the result.
**#21 Email notification per intervention** (`area:agent`) — dedicated SNS topic (distinct from alarms) with email subscription; one email for executed / no action / skipped by cooldown / error; DynamoDB history.
**#22 Dry-run and kill switch** (`area:agent`, `security`) — off by default.
**#23 DLQ and error handling** (`area:agent`, `reliability`).

## M4 — CD

**#24 Auto deploy to `dev` + smoke test** (`area:cd`).
**#25 `prod` deploy with manual approval** (`area:cd`).
**#26 Promote `last_good_lt_version`** (`area:cd`).
**#27 `destroy` workflow + budget alert** (`area:cd`, `cost`) — matches the "destroy after each session" decision.

## M5 — Hardening and docs

**#28 Dashboard auth + CloudFront HTTPS** (`security`, `dashboard`).
**#29 HTTPS on the ALB** (`security`) — optional, needs a domain.
**#30 Threat model, architecture diagram, key ADRs** (`area:docs`).
**#31 Release `v0.1.0`** (`release`) — PR `develop` → `main`, tag, release notes.

---

## CV contract check (before defending the project)

| CV claim | Issues that make it true |
| --- | --- |
| Detects CPU / service down / 5xx | 13 |
| LLM root-cause analysis (Bedrock) | 18 |
| Allowlisted actions, known incident classes | 18, 19 |
| Least-privilege IAM | 11 |
| Remediation via Systems Manager | 14, 20 |
| DynamoDB cooldown | 16 |
| Email notification of each intervention | 21 |
| Terraform | 9–14 |
| GitHub Actions CI/CD | 5–8, 24–27 |
