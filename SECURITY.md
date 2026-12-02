# Security Policy

## Reporting a vulnerability

Please do not open a public issue. Use GitHub's **private vulnerability reporting** (Security tab → Report a vulnerability). You will get an acknowledgement within 7 days.

## Supported versions

Only the latest release and the `develop` branch are supported.

## Security design summary

- **CI/CD identity:** GitHub OIDC to dedicated AWS roles; no long-lived keys. Read-only role for `plan`, separate role for `deploy`.
- **IAM:** least privilege, explicit ARNs, tag conditions; checked by `trivy config` in CI.
- **LLM safety:** allowlisted actions per alarm, confidence threshold, schema-validated output, delimited and sanitised log data, no tools exposed to the model, token cap, every decision logged.
- **Secrets:** AWS Secrets Manager; `gitleaks` in pre-commit and CI.
- **Data:** encryption at rest (KMS) for DynamoDB and S3, S3 public access blocked.
- **Automation:** Dependabot, `pip-audit`, `bandit`, `trivy fs`.

See `docs/threat-model.md` once available.
