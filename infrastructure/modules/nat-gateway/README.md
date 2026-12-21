# nat-gateway

Native managed outbound NAT with dedicated billable public IP. Remove/replace the Linux default UDR only in a reviewed migration; a NAT association cannot override a UDR to an NVA.

AzureRM 4.63.0. This module defines real resources but has not been deployed. See the [implementation status](../../../docs/implementation-status.md) for executed validation. Composition owns approval and cost gates. Never apply this module independently without approved scope.
