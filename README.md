# selfheal-aiops

An autonomous DevOps agent (AIOps) for a self-healing AWS infrastructure.

> **Status: under construction.** This README only states what is actually implemented. Features are ticked off as their issues are merged.

## What it does

An AWS workload raises CloudWatch alarms. The agent detects the incident, diagnoses the root cause with an LLM, fixes it through a bounded set of actions, and emails a report of every intervention.

**Core principle: the AI diagnoses, deterministic code decides and executes.**

| Alarm | Incident | Allowed remediation |
| --- | --- | --- |
| `cpu-high` | CPU overload | `scale_out` |
| `service-down` | Service stopped / unhealthy hosts | `restart_service` |
| `high-error-rate` | Elevated 5xx rate | `rollback_deployment` |

## Flow

```mermaid
flowchart LR
    A[CloudWatch Alarm] --> B[SNS alarm topic]
    B --> C[Lambda orchestrator]
    C --> D{DynamoDB cooldown}
    D -- locked --> N[Email: skipped]
    D -- acquired --> E[Collect context]
    E --> F[Bedrock - Claude<br/>JSON diagnosis]
    F --> G{Allowlist per alarm<br/>+ confidence}
    G -- no_action --> N2[Email: no action]
    G -- valid --> H[SSM Automation runbook]
    H --> N3[Email: action executed]
```

## Guardrails

- The LLM only returns a JSON diagnosis, validated against a schema. It has no AWS tools.
- Actions are allowlisted **per alarm**; anything else is rejected.
- Low confidence or LLM failure → `no_action` (fail-safe).
- Remediation runs through SSM Automation runbooks; the Lambda only holds `ssm:StartAutomationExecution` on those documents.
- DynamoDB cooldown prevents remediation loops.
- Least-privilege IAM, GitHub OIDC (no long-lived AWS keys), Terraform remote state.

## Repository layout

```text
.github/     workflows, issue/PR templates
infra/       Terraform (bootstrap, modules, envs)
src/agent/   orchestrator, ai, context, remediation, cooldown, notify
tests/       unit and integration tests
docs/        architecture, ADRs, runbooks, threat model
```

## Development workflow

Issue → feature branch → PR → squash merge into `develop`. Releases go `develop` → `main` with a semver tag. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Security

See [SECURITY.md](SECURITY.md).

## License

TBD (see issue #1).
