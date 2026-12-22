# Local acceptance: 2026-12-22

Environment: existing Ubuntu 24.04.4 WSL2, Docker Engine 29.10.2, Compose 2.40.3, Linux amd64, local profile. Source is the local implementation milestone committed with this evidence. All data/clients are synthetic. No Azure authentication/provisioning or hosted CI dispatch occurred.

## Corrected startup and monitoring

`make local-up` completed successfully: all three applications and both databases healthy; strict-TLS gateway, Prometheus and Grafana responded. The pinned monitoring images downloaded successfully after earlier bounded timeouts. Grafana's observed image size is about 2 GB; about 368 MiB of its 512 MiB runtime limit was used in one snapshot, not a performance benchmark.

Three real failures were diagnosed and corrected:

1. promtool config/rules parsed, but fixtures initially failed on a read-only `/tmp`. An isolated 64 MiB tmpfs fixed the fixture runner while retaining a read-only root, no network and dropped capabilities. Config, four rules and low/healthy-space fixtures then passed.
2. Prometheus ran, but Docker reported `9090/tcp: null` and host requests failed when it had only internal networks. Added a separate operator bridge. The API binds only the alias on that network; client/data bridges remain internal. Integration checks subsequently denied both clients access to every Prometheus interface and confirmed three live app targets.
3. Grafana initially failed with `failed to create new OS thread`. Bounded Go concurrency, 512 MiB memory, 512 tasks and disabled automatic plugin preinstallation allowed startup. Host/daemon limits were not modified.

The Docker daemon also restarted between short-lived automated WSL invocations, stopping containers. A temporary owned WSL session kept the distribution active during the remaining validation. No WSL settings, host firewall or unrelated service was changed.

Actual `make test-grafana` output:

```text
PASS Grafana rejects anonymous API access; authenticated dashboard has 8 provisioned panels
PASS Grafana datasource successfully queries the private Prometheus API
```

Credentials were read privately into request headers in process memory; they were not printed or passed on command lines. The administrative interface remains loopback-only. Grafana provisioning success does not establish production authorization boundaries.

## Integration and fault results

The corrected integration suite passed all **10 methods in 62.179 seconds** on 2026-12-21 UTC, including actual-IP client/DB isolation, private publishing rules, TLS/host/path routing, permissions/persistence, three live scrape targets and monitoring API denial. Earlier nine-method failures remain documented in [initial runtime evidence](2026-12-21-local-runtime.md).

The first full fault exercise on 2026-12-22 verified actual BackendUnavailable and DatabaseUnavailable alert firing, then failed an assertion that required exactly HTTP 502 with both backends stopped. The corrected test accepts and records 502 (upstream error) or 504 (timeout), both valid failure outcomes. Its complete rerun **passed all 12 locally supported scenarios**, including two explicitly labeled simulations (documentation-range outbound failure and synthetic disk-space alert). Three scenarios were skipped: SSH, bad route and VPN require authorized guest/routing infrastructure.

Sanitized actual final output:

```text
PASS actual Prometheus alert firing: BackendUnavailable
PASS actual Prometheus alert firing: DatabaseUnavailable
PASS gateway backend failure: all backends down returns 504
PASS round-robin observes both Client A backends
PASS eight requests served by healthy backend during controlled failure
PASS inter-client and unauthorized DB access denied by actual IP tests
PASS backup failure: intentionally corrupted copy rejected by checksum
PASS simulated disk-space alert: promtool fixtures trigger/clear alert without filling any disk
PASS isolated restore: schema and all records match; elapsed_seconds=7.23
PASS observed data loss: zero records in this controlled snapshot test; scheduled RPO unmeasured
PASS recreated application retains database record; disposable restore DB removed
PASS TLS gateway, Prometheus and Grafana respond
PASS app recreation/recovery; owned containers restored to healthy state
```

The 7.230-second interval covers disposable DB creation, restore, complete record comparison and permission checks. Backup creation and app recreation are outside that interval. Both this run and the earlier 9.257-second run met the local five-minute isolated-restore objective; neither measures host-loss recovery or a production RTO/RPO. No source database was overwritten.

## Final monitoring additions and rerun

After the full 12-scenario run, backup-operation telemetry and active gateway observations were added. Telemetry files expose only status/time/operation, are writable by the operator and mounted read-only into each client's apps. Unknown state is -1; no successful backup is invented. Client A's gateway probe verifies the local CA and hostname; Client B uses its own internal listener. All six Prometheus rules validated. Focused tests exercised the additional failure/clear assertions:

```text
PASS actual gateway outage fires GatewayUnavailable; other client gateway remains reachable
PASS gateway restored and actual gateway alert cleared
PASS actual private-gateway outage fires GatewayUnavailable; other client gateway remains reachable
PASS private-gateway restored and actual gateway alert cleared
PASS actual checksum verification failure fires BackupOperationFailed; Client B status unchanged
PASS verified archive restored and real backup alert cleared
Ran 10 tests in 56.858s
OK
```

The application HTTP suite also passed five tests in 1.072 seconds after rebuilding. `make local-report` refreshed actual service/client/backup state and the recorded integration receipt. These focused alert tests supplement the earlier full fault exercise; the full fault command was not rerun after adding the extra backup-alert assertion. Source milestones are `07ebec4` (tested local core) and `e2af54b` (tested alert additions).

## Static/security and cost boundaries

Seven guard/onboarding unit tests passed on 2026-12-22. Repository/Python/YAML/JSON/ShellCheck and Compose security/PyPI advisory checks passed. The editable Draw.io XML parsed successfully. Terraform's two roots/six mocked tests and Ansible syntax/production lint have separate dated evidence; the external Ansible dependency deprecation warning remains visible.

Checkov: 109 passed and 13 failed; Trivy module scan: five findings. Review [all dispositions](../security/scan-findings.md). Gitleaks directory and staged-diff scans passed. The Trivy image scan could not download its vulnerability DB even with a 20-minute timeout; image vulnerabilities are **unassessed**, not clean. No scanner exception silently enables a paid service or suppresses failures.

No cloud resources were created, no account was upgraded and no payment registered. Session-created Azure provisioning consumption is none; actual account charges remain unknown. Local storage, bandwidth and electricity consumption are not measured as LKR expenditure here. Azure and hosted CI remain disabled pending their separate prerequisites.

## Screenshot and teardown

After one final cached startup, the operations report observed all nine services running at **05:45:18 UTC**. The [actual Edge screenshot](../../screenshots/2026-12-22-local-operations.png) was visually reviewed for secrets and identifiers. It shows real container metrics and checksum observations, not a fabricated test or cloud dashboard.

`make local-down` returned PASS. Subsequent project-label queries returned **no containers and no networks**; only `azurecloudops-local_a-data` and `azurecloudops-local_b-data` volumes remained. Private credentials, backup archives/keys, receipts and image caches were preserved. The random restore database had already been removed by the recovery test. No Docker prune, unrelated deletion or cloud cleanup was performed. The demo is stopped after delivery.
