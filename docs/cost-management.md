# Cost management and zero-personal-spend policy

**Status:** policy and planning guidance only. No subscription, offer eligibility, balance, quota, prices, or resource inventory has been inspected. No cloud resources are deployed. This document is not a zero-charge guarantee.

## Non-negotiable boundary

Target personal expenditure is **zero**. Azure use is permitted only within account-verified free allowances or verified promotional credits that cover the complete proposed deployment. If eligibility or coverage is unknown, remain local only. The target multi-client architecture may not fit any particular free offer, especially when several VMs and their dependencies run together.

Free services have eligibility, quantity, duration, region, and SKU conditions. A product label or someone else's experience does not establish this account's entitlement. Verify the offer in the account and current terms immediately before proposing cloud work. See [Microsoft's free service guidance](https://learn.microsoft.com/en-us/azure/cost-management-billing/manage/create-free-services) and [free usage monitoring](https://learn.microsoft.com/en-us/azure/cost-management-billing/manage/check-free-service-usage). No fixed credit amount or free VM quota is promised by this repository.

## Alerts are not a cap

**Azure budget alerts are not hard spending limits.** Notifications do not stop resources or consumption, and billing data and alert evaluation can lag. Use them for visibility, never as proof that a zero-spend target is protected. See [Microsoft's budget documentation](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-acm-create-budgets).

Some credit-based offers have a subscription spending limit; availability depends on the offer and it does not cover every kind of charge. It is different from a budget and is not an arbitrary custom cap for pay-as-you-go. Do not remove a limit or upgrade an account automatically. Review exclusions and separately billed services. See [Azure spending limits](https://learn.microsoft.com/en-us/azure/cost-management-billing/manage/spending-limit). If a suitable safeguard and complete coverage cannot be established, use the local path.

## Required private cost worksheet

Before requesting deployment approval, prepare a private worksheet with the following fields. Publish only a sanitized summary without actual subscription identifiers or billing details.

| Field | Required review |
| --- | --- |
| Offer and eligibility | Actual account offer, available allowances, current remaining credit, expiry, exclusions, and billing currency |
| Scope | Reviewed revision/plan, resource inventory, region, exact SKUs, quantities, and dependencies |
| Duration | Start time, maximum run time, cleanup deadline before credit/offer expiry, and responsible operator |
| Estimate | Current unit prices, aggregate usage across all instances, traffic, storage, taxes/fees if applicable, and contingency |
| Coverage | Which verified allowance or credit covers each line item and estimated remaining margin |
| Safeguards | Available spending limit, notifications, manual usage checks, and actions if consumption or telemetry is uncertain |
| Cleanup | Approved deletion scope, retained resources, backup obligations, and post-cleanup billing review |
| Approval | Explicit manual authorization for this scope and cost assumptions; any change requires renewed review |

Use the [Azure pricing calculator](https://azure.microsoft.com/en-us/pricing/calculator/) with the exact inventory and verify account-specific terms separately. A calculator estimate does not establish free eligibility. Keep ample time and credit margin for delayed usage reporting and cleanup; do not run up to the displayed balance.

## Charge inventory

No row is presumed free, including a service implemented with open-source software.

| Component | Potential consumption and dependencies | Default |
| --- | --- | --- |
| Linux VMs | Runtime, size, image/software licensing, extra instances | No deployment |
| Managed disks, snapshots, images | Provisioned capacity, transactions where relevant, retained copies | No deployment |
| NICs, VNets, subnets, NSGs, routes | Review current meters and dependent services; no blanket free assumption | No deployment |
| Public IPs, VNet peering, bandwidth | Address allocation, traffic processing/transfer, internet egress | No deployment |
| Linux NAT, WireGuard, Nginx | VM, disk, public IP, data transfer, patching and backup | Planned software roles only |
| Terraform backend | Storage capacity/requests, networking, versioning and recovery | Not bootstrapped |
| Azure Monitor / Log Analytics | Ingestion, retention, alerts, queries/exports and associated storage | Disabled by default |
| Network Watcher features | Diagnostic feature, packet capture storage, flow/connection telemetry | Disabled by default |
| Prometheus / Grafana | Host compute, disk growth, retention, network traffic | Local future option; no cloud hosts |
| Backup / recovery | Backup instances, protected storage, snapshots, restores and transfer | No cloud service enabled |
| Native gateways and edge/security services | Application Gateway, VPN Gateway, NAT Gateway, Load Balancer, Firewall, Bastion, DDoS plans | Disabled by default |
| Other services | Registries, DNS zones/domains, Key Vault, Defender plans, managed Grafana/Prometheus, Site Recovery, premium Entra capabilities | Not enabled; separate review |
| GitHub Actions and artifacts | Runner minutes, storage, retention, and account limits | Manual workflows are allowance-gated; verify before dispatch |

Do not automatically enable trials, paid add-ons, managed native replacements, or diagnostic settings that create downstream charges. Feature flags in `.env.example` express intent only; there is no enforcing code in Phase 01.

## Runtime and cleanup discipline for later phases

1. Recheck coverage, expiry, quotas, and the precise resource list before approval. Keep the smallest useful lab and a short operating window.
2. Obtain explicit manual approval before provisioning, including state, identity, monitoring, and backup prerequisites. A green CI check is not approval.
3. Observe actual usage and credit consumption while the lab runs. If data is stale or costs differ, stop further provisioning and invoke the separately approved cleanup procedure.
4. Confirm VM power state. Guest shutdown may leave compute allocated; deallocation can stop VM compute billing, but disks and other retained resources can still incur charges. See [VM billing states](https://learn.microsoft.com/en-us/azure/virtual-machines/states-billing) and [VM cost planning](https://learn.microsoft.com/en-us/azure/virtual-machines/plan-to-manage-costs).
5. Review and approve deletion scope. Remove only project resources covered by that approval; preserve required recovery material under a reviewed retention plan.
6. Check for residual disks, snapshots, public IPs, storage, monitoring, backup retention, and shared resources. Review later usage reports because deletion does not erase incurred charges.

Shutdown schedules, budgets, quotas, and cleanup scripts are secondary controls, not a guaranteed spending cap.

## Local-only fallback

Phase 01 needs only existing Git and a text editor: review architecture, update documents, and run repository checks without Azure login or subscriptions. Do not install or run cloud tooling to review this phase.

A future local lab can use existing Linux VMs or containers to exercise Ansible, routing/firewalls, WireGuard, Nginx, Compose, Prometheus, Grafana, and restore procedures with synthetic data. A local Compose lab is now implemented; see deployment/local-deployment.md and implementation-status.md for real results. Local tests cannot prove Azure peering, NSG, RBAC, OIDC, or billing behavior. Existing hardware, electricity, storage, and software licensing still need consideration; local-only means no Azure provisioning, not that all real-world costs disappear.

References were consulted during Phase 01 on 2026-12-19. Pricing and offers must be reverified at deployment time.
