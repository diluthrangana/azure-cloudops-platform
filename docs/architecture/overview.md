# Architecture overview

AzureCloudOps separates infrastructure ownership: Terraform owns Azure resources, Ansible owns guest configuration, and Compose owns the minimal container workload. [Implementation status](../implementation-status.md) distinguishes code, local validation and actual execution. Nothing in this diagram is an Azure deployment claim.

```mermaid
flowchart TB
  Internet[Public HTTPS users] --> Hub
  Operator[Approved operator] -->|WireGuard| Hub
  subgraph Shared[PROPOSED shared RG / hub 10.0.0.0/16]
    Hub[One Linux gateway: Nginx / WireGuard / ProxyJump / NAT]
    Management[Reserved management subnet]
  end
  Hub <-->|Bidirectional peering| A
  Hub <-->|Bidirectional peering| B
  subgraph A[PROPOSED Client A RG / 10.1.0.0/16]
    AppA[Private application NICs/VMs] -->|5432| DBA[Private PostgreSQL VM / data disk]
  end
  subgraph B[PROPOSED Client B RG / 10.2.0.0/16]
    AppB[Private application NIC/VM] -->|5432| DBB[Private PostgreSQL VM / data disk]
  end
  Hub -->|Reviewed HTTPS SNAT| Egress[Approved external services]
```

Each client has separate lifecycle/RBAC scope and network tiers. No resource group acts as a packet filter. Explicit NSGs, routes, host controls and identity decisions supply isolation. The gateway consolidation is a credit-lab design tradeoff and single point of failure, not production HA. Two containers on one workstation demonstrate backend redistribution only.

The local topology uses two physically separate Nginx listener containers, three app containers, two independent PostgreSQL instances, Prometheus and Grafana. Networks are separated by client and tier; monitoring is a trusted multi-homed component with forwarding disabled. Prometheus binds its API only to its operator-network alias, while scraping private app interfaces. Grafana joins only the operator network. Loopback-published monitoring ports require this non-internal bridge on the tested Docker engine; client/data networks remain internal. Operator services can make outbound connections, so automatic Grafana plugin preinstallation, analytics and update checks are disabled. Backups remain on the local host and restoration uses disposable databases.

Native modules are separate opt-in code and stay disabled. Entra/RBAC/OIDC, remote state, private endpoints, cloud backup and paid monitoring need actual account/permission/cost review. See [network design](network-design.md), [gateway design](gateway-design.md), [production comparison](production-comparison.md) and [editable diagram](architecture.drawio).
