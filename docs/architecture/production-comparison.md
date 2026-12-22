# Lab versus production

| Lab property | Production improvement and tradeoff |
| --- | --- |
| One WSL host and one consolidated Azure gateway design | Separate failure domains, zone-aware compute and redundant ingress/egress; greater cost and operational complexity |
| Shared management/monitoring trust | Per-client identity and telemetry boundaries; dedicated subscriptions/tenants where required |
| Local self-signed certificate with explicit test trust | Managed certificate lifecycle and approved public/private PKI; never disable verification |
| Separate bridge networks and synthetic data | Azure NSGs, host policy, actual effective-route tests and application authentication/authorization |
| Two containers on one host | Multiple approved hosts/zones and controlled host failure exercises |
| Encrypted compressed local backups with co-located private key | Encrypted independent/offline copies, key recovery, retention, access audit and repeated restores |
| Minimal unauthenticated synthetic probe behind a restrictive proxy | Authenticated application API, least-privilege DB lifecycle and upstream TLS where required |
| Local mock Terraform tests | Reviewed authenticated plans, drift detection, encrypted locked state and measured Azure tests |
| Manual inactive CI/cloud workflows | Verified free allowance or approved funding, protected environments, OIDC and exact-plan integrity |

No production SLA, regulatory compliance, client employment, cloud deployment history or measured host HA is claimed.
