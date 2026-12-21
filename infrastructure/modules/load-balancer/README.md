# load-balancer

Internal Standard L4 load balancer with HTTP readiness probe, two-way rule and explicit NIC membership. NSG probe allowances and backend scope require separate verification; not public ingress or outbound NAT.

AzureRM 4.63.0. This module defines real resources but has not been deployed. See the [implementation status](../../../docs/implementation-status.md) for executed validation. Composition owns approval and cost gates. Never apply this module independently without approved scope.
