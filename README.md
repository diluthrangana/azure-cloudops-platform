# AzureCloudOps

**Enterprise Azure infrastructure provisioning and managed client hosting portfolio**
Author: Diluth Rangana · Individual educational project · [MIT](LICENSE)

AzureCloudOps models an MSP operating infrastructure for two fictional clients: a retail workload with public gateway access and a finance workload reachable only through private administration. Linux, networking, identity boundaries, automation, observability and recovery are the focus. The FastAPI application is a small hosting probe with synthetic data.

## Current status

The [34-section master specification](AzureCloudOps_Codex_Master_Prompt.pdf) drives implementation. The repository now contains a local Compose lab, 21 Terraform modules, core/native environment roots, nine Ansible guest roles, operational guards, tests and documentation. **No Azure resources have been deployed.** See [implementation status](docs/implementation-status.md) and [evidence](docs/evidence/README.md) for actual execution, failures and remaining work.

| Area | Current claim |
| --- | --- |
| Terraform core/native roots | Validated locally; six mock-provider tests passed; no authenticated Azure plan |
| Ansible | Guest roles and playbooks implemented; syntax and production-profile lint passed; guest runtime/idempotency not tested |
| Local hosting, isolation, TLS, monitoring, failover and restore | Locally tested: ten integration methods, backend failover, encrypted isolated restoration, Prometheus rules and authenticated Grafana provisioning |
| Unit/configuration/security checks | Onboarding and cost guard tests, ShellCheck, TFLint, Gitleaks and Python advisory checks executed; see evidence and scan limitations |
| CI | Seven manual workflows implemented; hosted allowance unverified, so execution is gated; no CI run claimed |
| Azure and native deployment | Disabled/BLOCKED on identity, billing protection, exact plan and separate operation approval |

**Implemented** means code exists. **Locally tested** means a recorded local command produced the stated result. **Terraform validated** does not mean Azure deployed or Azure tested. Unsupported and unexecuted requirements remain explicit in the status ledger.

Read the [delivery report](docs/final-delivery-report.md) for verified outcomes, milestone accounting, remaining blockers and the [real operations screenshot](screenshots/2026-12-22-local-operations.png).

## Local quick start

Use the existing Ubuntu WSL2 checkout. First startup downloads pinned images; private runtime credentials stay under Linux home.

```bash
make doctor
make local-up
make local-health
make local-test
make local-failover-test
make local-backup
make local-restore-test
make local-report
make local-down
```

Client A listens at `https://client-a.localhost:8443`; tests explicitly trust its generated local certificate. Prometheus and Grafana bind only to loopback ports 9090 and 3000. Client B and both databases have no host-published ports. See [local deployment](docs/deployment/local-deployment.md) for TLS trust, private Grafana credentials, teardown and storage behavior. A missing protected SSH key keeps doctor BLOCKED but does not prevent independent container tests.

## Architecture

```mermaid
flowchart TB
  Operator[Local operator] -->|Loopback HTTPS 8443| Public[Nginx public listener]
  Public --> A1[Client A app 1]
  Public --> A2[Client A app 2]
  A1 -->|Private PostgreSQL 5432| DBA[Client A database]
  A2 --> DBA
  Private[Nginx private listener: no host port] --> B[Client B app]
  B -->|Private PostgreSQL 5432| DBB[Client B database]
  Monitor[Prometheus: trusted monitoring paths] -.-> A1
  Monitor -.-> A2
  Monitor -.-> B
  Grafana[Grafana: loopback and authentication] --> Monitor
```

The local network topology is a simulation. The **proposed Azure topology** uses hub `10.0.0.0/16`, client spokes `10.1.0.0/16` and `10.2.0.0/16`, separate application/database subnets, private client NICs, explicit NSGs and UDRs, and a consolidated Linux gateway. Resource groups provide lifecycle/RBAC scopes, not network isolation. See [network design](docs/architecture/network-design.md), [gateway design](docs/architecture/gateway-design.md) and the [editable proposed diagram](docs/architecture/architecture.drawio).

## Profiles and expenditure policy

- **local** is the default. No Azure login/resources or paid telemetry. Existing hardware, electricity and connectivity are not measured here.
- **azure-core** is code-only until the actual offer, credits, spending protection, every meter, scope and operation are explicitly approved.
- **azure-native** contains optional native modules, all disabled. Gateway SKU/region, dependent resources, identity and network prerequisites need separate review.

Maximum authorized personal expenditure: **LKR 0 / USD 0**. Budget alerts are not spending caps; credits alone are not zero-cost protection. No payment registration, account upgrade, automatic apply/destroy or cloud workflow dispatch occurs. Cloud mutation wrappers deliberately refuse execution. Read [zero-cost policy](docs/cost-management/zero-cost-policy.md) and [cost analysis](docs/cost-management/cost-analysis.md).

## Repository map

| Path | Responsibility |
| --- | --- |
| `infrastructure/modules/` | Reusable Azure network, compute, storage, identity and native service modules |
| `infrastructure/environments/` | Disabled core/native composition and mock tests; provider locks |
| `infrastructure/clients/`, `infrastructure/policies/` | Synthetic client map and unassigned governance definition |
| `local-lab/`, `gateway/` | Compose networks/services, image locks, PostgreSQL initialization and Nginx |
| `applications/demo-service/` | Minimal non-root FastAPI probe and read-only live status UI |
| `ansible/` | Guarded Ubuntu guest roles/playbooks and safe inventory example |
| `monitoring/` | Actual scrape configuration, alerts and provisioned Grafana dashboard |
| `scripts/`, `tests/` | Setup, lifecycle, scans, onboarding, cost guards, connectivity/failover/recovery |
| `docs/`, `screenshots/` | Designs, runbooks, honest evidence, decisions and interview material |
| `.github/` | Manual validation workflows and blocked cloud workflow boundaries |

## Verification and limits

Run `make lint`, `make validate`, `make test`, `make security-scan` and the local commands above. Tests include real destination-IP deny attempts, app-to-own-DB readiness, separate listener behavior, backend identity, controlled failure and isolated restoration. Test files are not evidence until executed; [dated results](docs/evidence/README.md) are authoritative.

One host and a shared gateway cannot demonstrate host HA or production tenant isolation. VPN/NAT guest runtime, encrypted off-host backup, live Entra/RBAC/OIDC, Azure effective routes and cloud cost coverage remain separate requirements. See [production comparison](docs/architecture/production-comparison.md), [threat model](docs/security/threat-model.md) and [roadmap](docs/project-roadmap.md).

Start with [AGENTS.md](AGENTS.md), [development setup](docs/development-setup.md), [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md). For presentation, use the [project explanation](docs/interview/project-explanation.md), [technical questions](docs/interview/technical-questions.md) and [demo script](docs/interview/demo-script.md).
