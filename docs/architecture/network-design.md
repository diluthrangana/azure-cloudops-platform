# Network design

Azure status: **code implemented; local Terraform validation only; not deployed**. The master PDF replaces the earlier 10.10/10.20/10.30 illustrative ranges. Docker uses separately allocated local bridge ranges; these are not Azure addresses.

| Scope | Proposed CIDR | Role |
| --- | --- | --- |
| Hub | 10.0.0.0/16 | Shared lifecycle/RBAC group |
| Edge | 10.0.1.0/24 | Consolidated gateway at 10.0.1.4 |
| Management | 10.0.2.0/24 | Reserved, deny-all by default |
| GatewaySubnet | 10.0.255.0/27 | Reserved only; optional native VPN prerequisite |
| Client A | 10.1.0.0/16 | App 10.1.1.0/24; database 10.1.2.0/24 |
| Client B | 10.2.0.0/16 | App 10.2.1.0/24; database 10.2.2.0/24 |
| WireGuard clients | 172.16.100.0/24 | Per-peer /32 assignments |

The supported core contract constrains clients to canonical nonoverlapping 10.x.0.0/16 ranges, excluding 10.0, with distinct nested /24 tiers. Onboarding rejects conflicts, host bits and invalid counts. Real LAN/VPN/Azure conflicts still require environment inspection before deployment.

## Routing and return paths

Peering is configured in both hub/spoke directions, never directly between clients. Peering is non-transitive. A spoke route table sends `0.0.0.0/0` and `172.16.100.0/24` to `10.0.1.4`. The appliance subnet never receives a self-referential default UDR. More-specific system/peered routes still win over a default UDR; explicit NSGs and the appliance firewall prevent unauthorized east-west access.

The hub NIC permits IP forwarding, while Ansible owns Linux forwarding and nftables. Only reviewed HTTPS maintenance egress is allowed by default; package sources must use HTTPS or the policy needs a reviewed change. The NVA masquerades outbound client HTTPS and permits established return traffic. DNS uses AzurePlatformDNS on TCP/UDP 53. Broad internet SSH, direct workload ingress and public databases are absent. Direct VPN-to-workload forwarding is not enabled; use the gateway's ProxyJump and private application proxy. A return UDR alone does not grant VPN access.

Nginx terminates the external connection and opens a private upstream connection; workloads see the gateway source. Native gateway transit is disabled in core peering. WireGuard and native P2S must not simultaneously use the same address pool. Optional per-client private DNS links only that client and the hub.

## Allow/deny contract

| Source | Destination / port | Expected | Verification |
| --- | --- | --- | --- |
| Public application user | Client A gateway HTTPS | Allow | Local strict-TLS request; Azure ingress still untested |
| Public user/forged host/path | Client B | Deny | Public listener routing tests; no B host port |
| App A / App B | Own DB TCP 5432 | Allow | Readiness and record persistence per client |
| A to B and B to A, both tiers | App/DB actual IP and port | Deny | Integration direct-IP attempts with 2-second timeout |
| DB A to DB B and reverse | TCP 5432 | Deny | pg_isready no-response checks |
| Public proxy | Database TCP 5432 | Deny | Gateway direct-IP probe |
| Client A/B apps | Prometheus API TCP 9090 on every interface | Deny | Direct-IP integration checks; API binds only the operator-network alias |
| Internet | Client SSH/app/DB NICs | Deny | No public workload IPs in code; Azure effective NSG test pending |
| Approved administrator source | Hub UDP 51820 | Allow | Restricted NSG in code; WireGuard runtime pending |
| Gateway | Private SSH TCP 22 / app TCP 8000 | Allow | Mock NSG priority assertions; live guest tests pending |
| Unauthorized control-plane identity | Client resources | Deny | BLOCKED: live Entra/RBAC not configured |

NSG rules explicitly deny unmatched inbound/outbound traffic at priority 4000, before default AllowVNet rules. Authorized app-to-own-DB and hub-to-app/SSH rules precede broad 10/8 egress denial. Azure NSGs are stateful; test effective subnet/NIC policies and actual return traffic after approval.

Official references reviewed 2026-12-21: [VNet peering](https://learn.microsoft.com/en-us/azure/virtual-network/virtual-network-peering-overview), [explicit outbound access](https://learn.microsoft.com/azure/virtual-network/ip-services/default-outbound-access), [Docker networks](https://docs.docker.com/reference/compose-file/networks/). Docker bridge isolation is a local model, not an NSG implementation.
