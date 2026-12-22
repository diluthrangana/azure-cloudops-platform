# Cost analysis and unknowns

No Azure resources have been created by this implementation. Session-caused cloud provisioning consumption is none; actual account charges and historical resources are unknown because the account has not been authenticated or inventoried. No numeric cloud estimate is offered without an exact region/SKU/runtime and verified account offer.

The private worksheet consumed by `scripts/estimate-cost.sh --worksheet <ignored-json>` requires verification/expiry timestamps with timezones, a manually verified spending-protection statement, remaining credit and itemized `compute`, `disks`, `public-ip`, `peering`, `egress`, `storage`, `logs`, `backup`, `state`, `native-services` categories. Each item needs SKU or disabled reason, current HTTPS pricing source, unit price and quantity. It checks completeness, 24-hour freshness and a 25% contingency. Passing arithmetic still returns BLOCKED for deployment: a script cannot establish actual billing protection or approve an operation.

Use the [Azure calculator](https://azure.microsoft.com/en-us/pricing/calculator/) and actual offer terms. Include all six VMs in the full sample, separate data disks, OS disks, public IP, peering/egress, retained backups, state recovery versions and paid telemetry. A reduced client/app count changes capability coverage and requires a revised estimate. Do not run all machines merely to collect screenshots. Native services are disabled until individually priced and approved.

The [original detailed cost inventory](../cost-management.md) remains applicable. Hosted GitHub Actions have not been dispatched; repository/account free usage has not been verified. Local disk/RAM/network use is real and must fit the existing workstation.
