# Local runtime evidence: 2026-12-21

Environment: Ubuntu 24.04.4 WSL2 on the existing Windows checkout; Docker Engine 29.10.2, Compose 2.40.3, Linux amd64 pinned images, local profile. Synthetic clients/data only. Source at this checkpoint includes committed infrastructure milestone `c47bf5d` plus the local implementation subsequently committed with this evidence. No Azure resources or hosted CI run.

## Core startup and boundaries

Expected: two independent databases, three healthy application instances and two separated Nginx listeners, with no host DB/app/private-listener ports. Observed: all seven core services started; five app/DB health probes healthy. Initial public gateway startup failed with certificate permission denied because the entire 0700 TLS directory was mounted. Individual certificate/key bind mounts corrected the issue while preserving private host-directory permissions. No insecure TLS bypass was used.

Command: `python3 -m unittest discover -s tests/integration -p local_test.py -v`.

```text
test_cross_client_by_ip_both_directions ... ok
test_database_initiated_cross_client ... ok
test_database_permission_and_persistence ... ok
test_gateway_cannot_reach_database ... ok
test_monitoring_reports_actual_targets ... ERROR
test_no_database_or_private_listener_publishing ... ok
test_private_listener_from_authorized_management_path ... ok
test_public_host_header_and_path_boundaries ... ok
test_tls_and_app_endpoints ... ok
Ran 9 tests in 48.084s
FAILED (errors=1)
```

The monitoring error was connection refused: its image was still downloading and the service had not started. This run is eight passing methods and one error, not a complete integration pass. Denial tests use actual target IPs and bounded TCP attempts, avoiding the mistake of counting failed DNS lookup as isolation. Local Docker results do not establish Azure NSG or control-plane behavior.

## Failover, backup and recovery

Commands: `make local-failover-test`, `make local-backup`, `make local-restore-test` (executed in sequence through Make). Expected: observe both Client A instances, maintain service when one stops, restore both instance availability and synthetic data without overwriting the source database.

```text
PASS round-robin observes both Client A backends
PASS eight requests served by healthy backend during controlled failure
PASS backup client-a: compressed/encrypted dump and SHA-256 manifest
PASS backup client-b: compressed/encrypted dump and SHA-256 manifest
PASS backup client-a: compressed/encrypted dump and SHA-256 manifest
PASS isolated restore: schema and all records match; elapsed_seconds=9.257
PASS observed data loss: zero records in this controlled snapshot test; scheduled RPO unmeasured
PASS recreated application retains database record; disposable restore DB removed
```

Dump compression uses PostgreSQL custom format; established Fernet encryption happens before disk write. The restore compares all sorted records and confirms the app role cannot read the isolated restored table. The 9.257-second measure covers creation/restore/integrity/permission checks as implemented; it excludes backup creation, app recreation and host recovery. It is not a general production RTO. Backups and key remain on the same host; independent key recovery/off-host disaster recovery are not demonstrated.

`make local-report` also passed, writing private HTML/JSON from actual service/client/backup state. It explicitly reported monitoring unavailable at that time and does not fabricate test results or Azure deployment status.

## Pending acceptance

Full monitoring startup, promtool fixtures, live alert/fault checks, nine-method integration rerun, image vulnerability scan and final own-container teardown remain pending at this checkpoint. Later entries will preserve the initial failure and record actual corrected outcomes.
