# Static validation — 2026-12-21

Environment: existing Ubuntu 24.04.4 WSL2, Linux amd64, Windows-mounted checkout. Baseline revision `2ba1f10` plus the master implementation working tree; final commits are recorded in [status](../implementation-status.md). No Azure credentials, authenticated plan or resource operation was used.

| Command / scope | Expected | Observed |
| --- | --- | --- |
| `make setup` | Reuse tools; fail on missing protected key | BLOCKED: tools reused, dedicated SSH key absent |
| `make doctor` | Mandatory tools/Docker/key checked honestly | BLOCKED: one missing-key blocker; other mandatory discoveries and local Docker passed |
| `terraform init -backend=false -input=false` | Official pinned provider, no backend/bootstrap | PASS: AzureRM 4.63.0 installed with HashiCorp signature verification; locks generated |
| Core `terraform validate` | Schema and references valid | PASS |
| Core `terraform test` | Disabled default, approval rejection, overlap rejection, enabled mock policy | PASS: four tests, zero failures |
| Native `terraform validate` | Schema valid with no live service calls | PASS; initially found two deprecated property names, subsequently corrected |
| Native `terraform test` | All native defaults off; unreviewed enablement rejected | PASS: two tests, zero failures |
| TFLint 0.66.0 on both environment roots | No built-in Terraform lint findings | PASS, exit 0 for each; Azure-specific TFLint ruleset not installed |
| Ansible site syntax / ansible-lint production profile | All imported roles/playbooks parse and lint | PASS; existing dependency emits DSA deprecation warning, which is not a project lint violation |
| `make test` | Reject overlaps, bad counts/types, stale/budget-only coverage, remote Docker and cloud mutation | PASS: seven unittest methods, including multiple rejection cases |
| `make lint` | Bash/ShellCheck, Python/YAML syntax, links, whitespace, license and ignore checks | PASS on the checked working tree; later documentation must be rechecked before commit |
| `scripts/security-scan.py` | Safe Compose privileges/exposure and locked Python advisory review | PASS: local policy and no active official PyPI advisories for 16 locked dependencies at scan time |
| Gitleaks 8.30.1 directory scan with redaction | No detected secrets | PASS, exit 0; heuristic limitation remains and staged content is separately reviewed |
| Trivy 0.77.0 module configuration scan | Surface security/configuration findings | FAIL: five findings retained for review; see [assessment](../security/scan-findings.md) |

Sanitized actual result excerpts:

```text
Success! 4 passed, 0 failed.
Success! 2 passed, 0 failed.
Passed: 0 failure(s), 0 warning(s) in 20 files processed of 20 encountered.
Ran 7 tests
OK
PASS Compose configuration
```

These checks do not prove working Azure networking, guest idempotency, cloud availability, billing coverage or local runtime isolation. Full lab startup initially timed out after 900 seconds of image downloads before services started. No container-runtime success is inferred from static checks. Raw logs and scanner JSON remain ignored/private; the original LICENSE SHA-256 remained unchanged.
