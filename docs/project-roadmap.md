# Master implementation roadmap

The 2026-12-21 user authorization supersedes the earlier Phase 02-only scope. All feasible local phases are authorized, with unchanged LKR 0 and explicit cloud-operation approval boundaries. The PDF's 20 execution phases are the current denominator; older nine-phase proposals are historical.

| Phase | Scope | Status boundary |
| --- | --- | --- |
| 01 | Inspect/preserve/init repository | Implemented; original license preserved |
| 02 | Environment | Tools available; protected SSH key blocked |
| 03 | Architecture/cost controls | Implemented; no account-specific billing evidence |
| 04 | Terraform foundations | Pinned provider/locks; local validation |
| 05 | Compute/disk/NIC/network modules | Implemented and Terraform validated; not deployed |
| 06 | Hub/spoke/NSG/UDR/DNS | Implemented, mock-tested; Azure packet paths untested |
| 07 | Local lab | Nine services tested; stopped after verified teardown |
| 08 | Apps/DBs | Actual HTTP, DB privilege and persistence tests passed; synthetic data only |
| 09 | Proxy/LB | TLS routing and controlled backend redistribution tested; no host HA claim |
| 10 | VPN/NAT/SSH/native options | Modules/roles/templates; guest/VPN runtime not tested |
| 11 | Ansible hardening | Syntax/lint passed; guest idempotency pending |
| 12 | Monitoring | Three live targets, six rules, Grafana provisioning and real alert recovery tested; host collection disabled |
| 13 | Backup/recovery | Encrypted/compressed backups and isolated restore tested; off-host/key-recovery gap |
| 14 | Security/governance | Local checks and unassigned policy; live RBAC/OIDC blocked |
| 15 | CI/CD | Manual workflows implemented; free usage and cloud release controls unverified |
| 16 | Fault injection | 12 local scenarios passed; SSH, route and VPN cases require guest infrastructure |
| 17 | Integration/recovery verification | Ten integration methods and actual data/permission recovery passed; dated evidence retained |
| 18 | Client onboarding | Validated map generator and handover; third local client composition pending |
| 19 | Real Azure core | BLOCKED; no provisioning/cost authorization |
| 20 | Documentation/portfolio/Git | Delivered with actual evidence/screenshot and verified push through 384186c; final checkpoint records completion |

Completion requires demonstrated outcomes, not merely files. Review the per-section [status ledger](implementation-status.md), unresolved controls, real tests and actual commit/push state before resuming. Local simulation never counts as Azure-deployed completion. No percentage should classify blocked or partial phases as finished.
