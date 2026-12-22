# Application and environment smoke tests — 2026-12-21

Environment: Ubuntu 24.04.4 WSL2, Docker 29.10.2, Linux amd64. Working tree based on `c47bf5d`; application source and dependency lock are delivered in the subsequent local-lab milestone. No Azure credentials or resources.

## Application build and actual HTTP checks

Built `azurecloudops-demo:local` from the locked official Python manifest and 16 hash-locked wheels. Build exited 0. Application contracts ran in a disposable, read-only, non-root container with no external network, dropped capabilities, no-new-privileges, 160 MiB memory and no published ports.

Command: `python3 scripts/test-application.py` (also `make test-app`). Expected: liveness succeeds without a DB; readiness/data operations fail 503; invalid input fails 422 before DB access; metrics reflect unavailable DB; unknown paths fail 404; server exits within its shutdown timeout.

Actual sanitized output:

```text
test_dashboard_and_unknown_path ... ok
test_database_outage_is_not_masked_as_ready ... ok
test_liveness_and_real_status_without_database ... ok
test_metrics_reflect_failed_database ... ok
test_record_validation_before_database_access ... ok
Ran 5 tests in 1.032s
OK
```

The disposable container was removed automatically. This is an actual HTTP test, but it does **not** prove working PostgreSQL, public TLS routing, cross-client isolation, load distribution, monitoring or restoration.

## Development smoke tests

Command: `bash scripts/test-local-environment.sh` (also `make test-local`). Expected: local tool/version checks, Ansible localhost ping, loopback TCP exchange and two owned hello-world runs succeed without Azure authentication.

First attempt: FAIL, both image-dependent checks timed out at 180 seconds during download. After caching/importing the exact pinned official image, rerun produced:

```text
PASS Disposable hello-world container
PASS Docker Compose configuration
PASS Docker Compose disposable service
Results: 0 failure/blocker(s), 0 warning(s).
```

Owned smoke containers were removed. The separate doctor check still reports the missing protected SSH key as BLOCKED; smoke success does not erase that blocker.
