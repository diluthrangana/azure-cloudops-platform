# Project-specific technical questions

Answers describe the implemented design and its actual boundaries; use the status/evidence ledger for executed results.

## 1. What is AzureCloudOps?

An individual MSP-style infrastructure portfolio with fictional clients, a local container lab and Azure IaC. It is not a production MSP deployment.

## 2. What is actually deployed in Azure?

Nothing. Local validation and mock providers do not establish Azure deployment, quota, cost or runtime behavior.

## 3. Why keep the application small?

Health, database readiness, instance identity and synthetic records exercise infrastructure without turning the project into an application product.

## 4. Why hub and spoke?

A hub centralizes approved administration/ingress/egress while separate client spokes support explicit network and lifecycle boundaries.

## 5. Does a resource group isolate traffic?

No. It supplies management/RBAC/lifecycle scope; NSGs, routing and host controls enforce packet policy.

## 6. What address plan is used?

Proposed Azure hub 10.0.0.0/16, client A 10.1.0.0/16, client B 10.2.0.0/16 and VPN pool 172.16.100.0/24. Docker bridge addresses are a different local simulation.

## 7. How are CIDR overlaps rejected?

Onboarding uses canonical ipaddress networks, containment/overlap checks and reserved hub/VPN ranges; Terraform restricts clients to distinct 10.x /16s with nested /24 tiers.

## 8. Why separate application and DB subnets?

They allow tier-specific policy: application ingress from the proxy and DB access only from the same client app tier.

## 9. Are client VMs publicly addressable?

Core code attaches no public IP to client NICs. Only the hub has an explicitly reviewed public IP.

## 10. How do NSG priorities matter?

Lower numeric priority is evaluated first. Narrow allows precede explicit deny rules, which precede Azure default AllowVNet behavior.

## 11. Are NSGs stateful?

Yes. Return traffic for an allowed flow is tracked; independent new connections still need policy evaluation.

## 12. What is an ASG?

An application security group groups NIC membership for NSG rules. Creating the optional ASG module alone creates no membership or permissions.

## 13. Is VNet peering transitive?

No. Hub peering does not automatically allow one spoke to route through another; an appliance needs explicit routes and forwarding.

## 14. Why configure peering both ways?

Each directional peering is a separate resource. Required access/forwarded-traffic settings must be reviewed on the receiving side.

## 15. What does a UDR do here?

A workload default route points to the Linux appliance, with an explicit VPN-pool return route. More-specific system routes can still win.

## 16. Why can a default route cause unexpected isolation failures?

A shared appliance can forward to another client if host rules allow it. NSGs and appliance east-west denies are both required.

## 17. What is asymmetric routing?

Forward and return packets traverse incompatible paths or stateful devices, causing allowed traffic to fail despite apparently correct one-way routes.

## 18. Why enable NIC and OS forwarding?

Azure NIC forwarding permits transit at the NIC boundary; Linux forwarding permits routing inside the guest. Both are needed for an NVA.

## 19. Linux NAT versus Azure NAT Gateway?

Linux NAT is self-managed guest forwarding/SNAT on a VM. Native NAT Gateway is a managed, separately billed outbound service.

## 20. Why not rely on default outbound access?

The design requires an explicit reviewed egress path and private subnets; implicit outbound behavior is not an operating contract.

## 21. What egress does the core policy allow?

Azure platform DNS and reviewed HTTPS maintenance traffic. Package repositories or other protocols need an explicit policy review.

## 22. Why is Client B absent from the public proxy?

It has a separate proxy process/network listener without a host port. A public Host header or path cannot select a backend that is not configured there.

## 23. Nginx versus Application Gateway?

Nginx is self-managed L7 proxy software. Azure Application Gateway is a managed native L7 service with different subnet, identity, SKU and cost requirements.

## 24. L4 versus L7 load balancing?

L4 distributes transport connections; L7 can select routes using HTTP properties. The local lab uses Nginx upstream routing; the optional native LB is internal L4.

## 25. Does open-source Nginx provide this lab active health checks?

No. The configured upstream uses passive failure detection and retry limits. Prometheus probes do not automatically remove Nginx backends.

## 26. What does backend failover prove?

Successful requests during one controlled container failure demonstrate local backend redistribution, not host/zone availability.

## 27. Why reload Nginx after app recreation?

Static service-name resolution can retain old container IPs. The recovery procedure reloads the proxy after replacement.

## 28. How is local TLS tested?

Tests explicitly trust the generated lab certificate and verify its hostname/IP. They never use insecure TLS flags or alter the global trust store.

## 29. Why is the TLS certificate not production-ready?

It is self-signed and short-lived for the local lab; production needs approved issuance, renewal, revocation and key custody.

## 30. What is ProxyJump?

SSH establishes the destination connection through a jump host while the operator retains the destination private key locally and verifies host keys.

## 31. Why avoid agent forwarding?

A compromised gateway could abuse an available forwarded agent. ProxyJump does not require copying a private key or broadly forwarding an agent.

## 32. How is WireGuard identity managed?

Each peer has its own key and narrow /32 tunnel assignment. Entra removal does not automatically revoke that peer.

## 33. P2S versus S2S VPN?

Point-to-site connects an individual client to the network. Site-to-site connects networks through gateways. P2S code and S2S architecture have separate status.

## 34. Why are native VPN services disabled?

They need regional/SKU/prerequisite and billing review plus explicit approval; a working local simulation is the default fallback.

## 35. How is private DNS scoped?

Optional per-client zones link the client VNet and hub. Name resolution does not authorize a network flow.

## 36. How would you troubleshoot failed connectivity?

Check address, route, DNS, listener, source/destination policy and return path in order, with a bounded probe and expected outcome.

## 37. Which Network Watcher features help?

Effective rules/routes, IP flow verify, next hop and connection troubleshooting can narrow a fault. Permission and potential feature charges must be reviewed first.

## 38. Stopped versus deallocated?

A guest can be stopped while compute remains allocated. Deallocation can stop VM compute billing but disks, IPs and other retained resources can still charge.

## 39. Why separate database data disks?

Database data should outlive replacement of an OS/app component. Code attachment alone does not format, mount or test the disk.

## 40. What is cloud-init used for?

Minimal initial SSH security configuration. Ansible owns subsequent guest settings to avoid competing configuration ownership.

## 41. Why disable password/root SSH?

It reduces exposed authentication paths. Verify existing authorized keys and a recovery path before changing a real host.

## 42. Terraform versus Ansible?

Terraform manages Azure resource lifecycle; Ansible configures guest OS/services; Compose manages the minimal container workload.

## 43. What do Terraform mock tests establish?

They test configuration contracts without Azure credentials, including disabled defaults and policy wiring. They do not validate quota, API deployment or packet behavior.

## 44. Why commit provider locks?

Locks preserve reviewed provider selections and package checksums across initialization. They do not themselves secure mutable state.

## 45. Why protect state and plans?

They can contain secrets and identifiers even when outputs are marked sensitive. Use approved encrypted access-controlled locking/recovery before live deployment.

## 46. What is least-privilege RBAC?

Grant only necessary control-plane actions at the narrow client/shared resource scope, with identity bootstrap separately approved.

## 47. Managed identity versus stored secrets?

Managed identity supports workload authentication without a stored client secret, but its scope/roles must still be approved and limited.

## 48. What is GitHub OIDC federation?

It exchanges a scoped workflow identity for short-lived cloud credentials; trust subjects, permissions and protected environments still require explicit configuration.

## 49. Why does the project not enable OIDC now?

Actual account identity and protected-release prerequisites are unverified. Blocked workflows request no cloud token rather than pretending federation exists.

## 50. How are container privileges reduced?

Non-root workloads, read-only roots, bounded tmpfs, dropped capabilities, no-new-privileges, resource limits and no Docker socket mounts.

## 51. How are PostgreSQL permissions separated?

Each client has its own instance and credentials; applications use a restricted SELECT/INSERT role, not the bootstrap administrator.

## 52. What does readiness measure?

The app can query its own schema within a timeout. Liveness can succeed while readiness fails during a database outage.

## 53. What does Prometheus up mean?

The target was successfully scraped. It does not prove DB availability, user-visible correctness or cloud resource health.

## 54. Are workstation CPU/disk metrics collected?

No. Host collection is disabled. The dashboard distinguishes actual application/process metrics from unavailable host/cloud metrics.

## 55. What is a verified backup?

A backup that can be restored to an isolated target and whose schema/data are checked, not merely a successful pg_dump exit.

## 56. How are RTO/RPO reported?

Record measured local restore duration and observed snapshot data loss separately from targets. Scheduled RPO and Azure recovery remain unmeasured.

## 57. Why restore into a disposable database?

It tests recovery without overwriting the source. Cleanup removes only the generated test target.

## 58. What happens if the whole local host is lost?

Co-located backups can be lost too. Encrypted independent backup and key-recovery exercises are outstanding production requirements.

## 59. Do budget alerts guarantee LKR 0?

No. They notify and may lag. Actual offer/spending protection, coverage, expiry, complete costs and explicit approval are required.

## 60. What is the main portfolio limitation?

Azure has not been deployed or tested. Local results and static validation must be described accurately, with remaining VPN/guest/identity/billing gaps.
