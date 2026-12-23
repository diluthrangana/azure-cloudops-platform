# Static scanner findings

On 2026-12-21, Trivy 0.77.0 found no materialized resources when scanning the disabled environment defaults. That result alone is insufficient. A separate scan of every module returned **FAIL with five findings**, plus warnings about unbound module variables:

| Finding | Assessment and disposition |
| --- | --- |
| AZU-0068 VM not attached to network | Standalone module input is unknown to the scanner. The core composes an explicit NIC into every VM and validates it with mock tests. Actual Azure attachment remains untested. |
| AZU-0010 trusted Microsoft services storage bypass | Storage explicitly uses `bypass = ["None"]` and public networking off. Retaining this stricter default avoids expanding access just to satisfy a generic recommendation. Future required service access needs a narrow review. |
| AZU-0057 storage logging | Not enabled: telemetry destination, retention, privacy and cost are unapproved. This remains a production visibility gap. |
| AZU-0058 geo-redundant storage | Local redundancy is a lab cost choice; geo-redundant recovery is not claimed and needs separate coverage review. |
| AZU-0060 customer-managed storage keys | Platform encryption and infrastructure encryption are configured. Customer-managed key custody/rotation/recovery and dependent Key Vault costs are not implemented. |

No blanket suppressions were added and no paid feature was enabled to obtain a green result. Raw JSON is ignored local evidence; publish only sanitized findings. These are configuration checks, not Azure integration or image vulnerability results. Gitleaks and the official PyPI dependency advisory check have separate scope and recorded outcomes.

## Checkov

Checkov 3.4.15 was installed into a per-user pipx environment from official PyPI. `checkov -d infrastructure --framework terraform --quiet --output json --skip-download` ran on 2026-12-21 without a platform API key: **109 passed, 13 failed, zero skipped, zero parsing errors, 50 resources inspected**. No external module download was requested. These remain failed scanner results, with the following review:

| Findings | Treatment |
| --- | --- |
| CKV_AZURE_93, CKV2_AZURE_1 | Customer-managed disk/storage encryption keys are not implemented; platform encryption is not independent customer key custody. |
| CKV_AZURE_43 | Unknown account name in an unbound module. Added explicit 3-24 lowercase alphanumeric input validation; Checkov still cannot resolve the disabled root's private input. Global availability remains unverified. |
| CKV_AZURE_33, CKV2_AZURE_21 | Queue/Blob diagnostics not enabled; destination, privacy, retention and cost are unapproved. |
| CKV_AZURE_36 | Deliberate storage bypass `None`, as above; do not broaden access to satisfy this recommendation. |
| CKV_AZURE_206 | LRS chosen in the disabled optional storage module; no regional disaster-recovery claim. |
| CKV_AZURE_178 | VM module explicitly disables password authentication and declares `admin_ssh_key`; actual private public-key input is unavailable during this scan. No VM has been deployed. |
| CKV2_AZURE_32, CKV2_AZURE_33 | Key Vault/storage private endpoints are missing. Public access is disabled; native modules are not operational end-to-end until approved private connectivity is composed. |
| CKV_AZURE_120 | Optional Application Gateway uses Standard_v2, not WAF. No WAF protection claim; a WAF SKU requires separate design and cost approval. |
| CKV2_AZURE_31 (two findings) | NSGs are attached in core composition through explicit subnet association resources, outside the reusable subnet module. Mock tests/static validation are not Azure effective-rule evidence. |

The storage-name validation change did not reduce the scanner count; the rerun retained 13 findings. Nothing was marked suppressed or passed merely because it had an explanation.

## Image scan limitation

A 2026-12-23 retry using the existing Trivy 0.77.0, explicit local Docker image source and a three-minute scanner timeout also exited 1 while downloading the DB from `mirror.gcr.io/aquasec/trivy-db:2`. No usable image report was produced. See [restart evidence](../evidence/2026-12-23-resumption.md). This remains an unresolved assessment, not a clean scan.

`trivy image --timeout 20m --scanners vuln --offline-scan --format json --output .local/trivy-app.json azurecloudops-demo:local` failed while downloading the vulnerability database from the official default mirror. The observed error was `context deadline exceeded`. No usable image-vulnerability result was produced. Dependency advisory and IaC results do not substitute for this missing image/OS assessment.
