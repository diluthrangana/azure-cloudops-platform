# Project explanation

## 30-second introduction

AzureCloudOps is my individual Azure infrastructure and operations portfolio. I model two fictional MSP clients with private databases, separate networks and public versus private gateway access. I built Terraform and Ansible artifacts plus a local Docker lab to exercise service health, isolation, failover and recovery. Azure remains undeployed under a strict zero-personal-spend policy; I distinguish local evidence from cloud validation.

## Two-minute technical explanation

Terraform separates reusable modules from composition and represents clients as a validated map. Core code models a hub and isolated spokes, private client NICs, explicit NSGs, peering and NVA routes. Mock tests check disabled defaults and policy wiring without Azure credentials. Native gateways and other billable options live in a separate disabled root.

The local workload uses a minimal FastAPI service with independent PostgreSQL instances. Two Client A backends sit behind a strict TLS Nginx listener; Client B uses a separate unpublished listener. Applications have restricted DB permissions. Prometheus/Grafana show observed metrics, and the read-only UI labels unavailable cloud/host information rather than hardcoding success.

Operational tests attempt actual-IP cross-client traffic, inspect private-port exposure, observe backend identities, stop owned components, create checksummed backups and restore into disposable databases. Present only the results actually recorded in dated evidence. Ansible roles are guarded against personal-host execution, while cloud scripts/workflows remain blocked until identity, billing and exact-operation approval exist. The key tradeoffs are one-host failure exposure, a consolidated gateway design, and unimplemented encrypted off-host recovery and live Azure identity/network validation.

## Recruiter and profile summaries

Recruiter: Infrastructure-focused portfolio covering Linux, networking, IaC, observability and recovery with explicit verification and expenditure boundaries.

LinkedIn: Building AzureCloudOps, an individual MSP-style infrastructure lab with Terraform, Ansible, Docker, Nginx, PostgreSQL and Prometheus/Grafana. Published claims separate local tests, Terraform validation and undeployed Azure designs; no real clients or production experience are implied.

GitHub description: Local-first Azure infrastructure and MSP operations portfolio: isolated synthetic clients, validated IaC, guarded automation and honest test evidence.
