# vpn-gateway

Native route-based P2S OpenVPN gateway with public trust certificate only. Requires GatewaySubnet /27+, zone/SKU/region review, individual client certificate custody and revocation. WireGuard and native P2S cannot share the same pool concurrently. S2S remains architecture-only; no fake connection is created.

AzureRM 4.63.0. This module defines real resources but has not been deployed. See the [implementation status](../../../docs/implementation-status.md) for executed validation. Composition owns approval and cost gates. Never apply this module independently without approved scope.
