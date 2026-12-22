# Azure core deployment gate

**BLOCKED / NOT DEPLOYED.** Code and mock tests are independent of an approved live deployment. No region, quota, VM SKU or image version has been verified in an actual account.

1. Obtain private account access and inspect offer eligibility, remaining credits, expiry, spending-limit coverage/exclusions and billing settings. Do not register a payment method or upgrade an offer. Unknown protection means local-only.
2. Complete the [cost analysis](../cost-management/cost-analysis.md), including every dependent meter and a cleanup deadline before credit expiry. Do not infer LKR 0 from alerts, credits alone or configuration flags.
3. Confirm the exact region, available VM SKU, pinned Ubuntu image version, quantity and storage. Review the proposed CIDRs against real host/VPN/Azure routes.
4. Review the Terraform revision, NSGs, peering, route tables, appliance forwarding, least-privilege identity and encrypted/locked state design. State backend creation is a separately approved operation.
5. Provide private parameters in an ignored file. Run a separately approved authenticated plan with provider registration disabled. Protect the plan and state. A mock plan never establishes Azure SKU, quota or permissions.
6. Obtain explicit manual approval for the actual operation and exact plan/revision. The current wrappers and workflows intentionally refuse live execution; enabling a reviewed release path is an additional implementation task.
7. After approved provisioning, configure only authorized guests, test effective routes/NSGs and allowed/denied flows, validate VPN/return paths, exercise restoration, record sanitized evidence and obtain separate cleanup approval.

The core root models a single shared Linux gateway, 1-3 clients, one database VM per client and 1-2 app VMs per client. The supplied full map creates six VMs including the hub. That is an architecture option, not a funded recommendation. All client NICs are private. Public SSH is absent. Optional private DNS is off. Managed disks, the gateway public IP and peering traffic require cost coverage even while VMs are deallocated.

The gateway role consolidation is a lab single point of failure and trust concentration. Azure availability, egress, operating-system configuration and database disk setup have not been demonstrated by Terraform validation.
