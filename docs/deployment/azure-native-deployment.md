# Optional native services

**DISABLED / NOT DEPLOYED.** `infrastructure/environments/azure-native` is a separate root with no resources by default. It admits exactly one explicitly selected feature per enabled instance to avoid accidental bulk deployment. Resource modules require separately supplied approved prerequisite IDs; no hidden network/backend bootstrap occurs.

| Module | Real configuration in code | Required integration review |
| --- | --- | --- |
| Application Gateway | Standard_v2, HTTPS SNI listener, certificate reference, backend pool, readiness probe | Dedicated subnet, approved Client A backends, Key Vault reachability/identity, NSGs, application write authorization; no private-client route |
| VPN Gateway | VpnGw1AZ, zone-redundant IP, OpenVPN P2S certificate auth | GatewaySubnet, regional zones/SKU, client cert lifecycle, nonoverlapping pool, peering transit/return routes |
| NAT Gateway | Standard NAT, dedicated IP, subnet association | Replace Linux NVA UDR in a reviewed migration; keep client isolation |
| Load Balancer | Internal Standard frontend, HTTP readiness, TCP 8000 rule, NIC pool membership | Private address, same-client backend membership, NSG probe/service rules |
| Bastion | Basic SKU and static IP | Dedicated AzureBastionSubnet /26+, required platform NSG rules and RBAC |
| Managed identity / ASG | Identity and application security group resources | Separate least-privilege role assignments / NIC memberships |
| Key Vault | RBAC, purge protection, public networking disabled | Private endpoint/DNS and approved roles; no usable secret data plane by default |
| Storage | HTTPS, OAuth, private container, version/retention settings | Private connectivity, identity permissions and retention costs |
| Monitoring | Optional CPU platform metric alert | Evaluation cost review and approved notification destination; no log ingestion |

Subnet requirements reviewed 2026-12-21: [Application Gateway infrastructure](https://learn.microsoft.com/en-us/azure/application-gateway/configuration-infrastructure), [Bastion settings](https://learn.microsoft.com/en-us/azure/bastion/configuration-settings). Bastion needs /26 or larger; Application Gateway v2 recommends /24. `GatewaySubnet` is reserved as `10.0.255.0/27` in the core design, not automatically created.

S2S VPN, Azure Firewall, Virtual WAN, managed backup and Site Recovery remain architecture-only. No placeholder module is presented as an implementation of them. Native cost, regional availability, authenticated planning, deployment and runtime tests remain unverified. Never treat a module's presence as permission to enable it.
