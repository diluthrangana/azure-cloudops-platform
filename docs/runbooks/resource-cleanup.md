# Resource cleanup

Local: make local-down removes owned containers/networks and retains data. Explicit local reset deletes only project Compose data volumes. Generated secrets/backups persist for reviewed retention. Cloud: inventory exact owned resources and dependencies privately, including VMs, disks, snapshots, public IPs, NICs, gateways, storage, routes, NSGs, resource groups and telemetry. Obtain separate deletion/retention approval; never remove locks or unrelated resources. The Azure cleanup wrapper currently refuses mutation. Check leftovers and delayed billing after any future approved teardown.

See [implementation status](../implementation-status.md) for actual tests and [zero-cost policy](../cost-management/zero-cost-policy.md) for approval boundaries.
