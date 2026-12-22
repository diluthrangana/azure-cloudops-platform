# AzureCloudOps delivery report

The local infrastructure core is implemented and tested. All 34 master-specification sections were assessed, with remaining requirements explicitly tracked. **The full specification is not 100% complete: Azure core/native services have not been deployed, and guest/security/CI prerequisites remain.** The original MIT license and existing project work were preserved.

## Completion and deployment status

The denominator is the PDF's 20 execution phases, each counted once. **13/20 (65%) are complete**, including reviewed documentation and verified push. Seven partial/blocked phases count zero. This is a milestone count, not an effort estimate or claim that all requirements are fulfilled. See the authoritative [phase ledger and all 34 sections](implementation-status.md).

| Profile | Actual status |
| --- | --- |
| local | Nine-service lab built, exercised and documented with real evidence. Container networking is a simulation of the proposed Azure topology. |
| azure-core | Terraform validated, six total core/native mock tests passed; no authenticated plan, deployed VM or Azure packet-path test. |
| azure-native | Optional modules validated, all disabled. Native gateway deployment/testing, private connectivity and identity integration remain blocked/incomplete. |

The local topology has two independent PostgreSQL databases, two Client A apps, one Client B app, separate public/private Nginx listeners, Prometheus and Grafana. Workload/DB/private-listener ports are unpublished; public TLS and monitoring bind only to loopback. Client apps cannot access the operator-bound Prometheus API. Apps run non-root with read-only roots, dropped capabilities, bounded resources and least-privilege database access.

There are 21 reusable Terraform modules covering network, compute, disks, routing, DNS, identity, storage and optional native services. Core composition uses a validated client map, private NICs, explicit NSGs and UDRs. Nine Ansible roles/seven playbooks cover common setup, hardening, Docker, Nginx, WireGuard, NAT, PostgreSQL, monitoring and backup; only their syntax/lint has executed. Seven manual CI workflows are implemented with pinned actions and free-usage gates; cloud workflows refuse execution.

## Verification

- Ten real local integration methods passed; latest run 56.858 seconds. Tests cover actual-IP cross-client and DB denials, allowed DB access, TLS/host/path routing, private listener boundaries, persistence, monitoring targets and administrative API isolation.
- Five isolated application HTTP tests passed. Seven guard/onboarding unit methods passed. Environment smoke checks passed; doctor correctly remains nonzero for the missing protected SSH key.
- Both A backend identities were observed; eight requests succeeded while one backend was stopped. This proves backend redistribution on one host, not host HA.
- Encrypted compressed backups were created for both clients. Latest isolated restore took 7.230 seconds for creation/restore/integrity/permission checks, matched all records and removed the disposable DB. App recreation preserved data. This excludes backup time, app restart and host recovery; scheduled production RPO is unknown.
- Twelve local fault scenarios passed, with SSH/bad-route/VPN cases explicitly skipped. Real backend/DB alerts fired. Additional public/private gateway and backup-failure alerts fired and cleared after scoped recovery; other-client behavior was checked.
- Six Prometheus rules and synthetic low/healthy-space fixtures validated. Grafana rejected anonymous API access, loaded eight provisioned panels and queried the actual datasource.
- Terraform formatting/validation, TFLint, six mock tests, Ansible syntax/production lint, ShellCheck, Python/YAML/JSON/link/license checks and staged Gitleaks checks passed. Checkov retained 13 findings and Trivy modules five; [review](security/scan-findings.md). Image vulnerabilities remain unassessed because the DB download timed out. No scan finding was silently reclassified as passed.

See [dated acceptance and failure corrections](evidence/2026-12-22-acceptance.md), [initial recovery evidence](evidence/2026-12-21-local-runtime.md), and the [actual operations screenshot](../screenshots/2026-12-22-local-operations.png).

## Cost, Git and remaining work

Maximum authorized personal expenditure remains **LKR 0 / USD 0**. No Azure resource, paid service, payment registration, account upgrade or hosted CI run was initiated. No new Azure provisioning consumption was created; actual account billing and existing resources remain unknown. A numeric cloud estimate requires actual offer/credits/spending protection, region/SKU/quantity, dependent meters and separate operation approval. Budget alerts are not spending caps.

Verified pushed milestones: `c47bf5d` infrastructure/guarded guest automation; `07ebec4` tested local lab; `e2af54b` gateway/backup alert recovery; `384186c` documentation/evidence. The existing `origin/main` accepted the push. This final checkpoint records that delivery; the current repository HEAD is its subsequent documentation revision. No force push or unrelated repository creation.

Remaining requirements: private passphrase-protected SSH key entry; complete guest app/schema/disk/encrypted-backup rollout and idempotency; authorized VPN/NAT/SSH/routing tests; live Entra/RBAC/OIDC and protected deployment controls; verified CI allowance; account-specific billing protection and explicit Azure operation approval; missing native private connectivity; image vulnerability assessment; independent backup-key/off-host recovery. No personal-host hardening or route changes were substituted for authorized guest tests.

## Local demonstration and CV wording

From an open Ubuntu terminal in this checkout:

```bash
make local-up
make local-health
make local-test
make local-report
make local-down
```

Client A: `https://client-a.localhost:8443`. Tests explicitly trust its local certificate; no insecure TLS bypass or global trust change is used. Grafana credentials remain private. Follow the [local guide](deployment/local-deployment.md). Teardown removes owned containers/networks and retains synthetic volumes, credentials and backups.

Verified CV wording: **Built and tested a nine-service, two-client infrastructure lab with TLS routing, network isolation, Prometheus/Grafana, backend failover and encrypted recovery; authored 21 validated Azure Terraform modules and guarded Ansible automation under a zero-personal-spend policy. Azure deployment remains unperformed.** [Full portfolio wording](interview/cv-project-description.md).
