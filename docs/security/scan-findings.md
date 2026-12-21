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
