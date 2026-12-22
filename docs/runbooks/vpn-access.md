# WireGuard administration

Supply server key and one public key plus /32 tunnel address per peer through private inventory. The server template uses 172.16.100.1/24. A client template should restrict AllowedIPs to the hub tunnel address and explicitly approved private services, never 0.0.0.0/0 by default. Enable only reviewed nftables/forwarding changes on an approved appliance. Validate tunnel handshake, private listener access, forbidden routes and return traffic. No live VPN has been configured; native P2S and S2S statuses remain separate.

See [implementation status](../implementation-status.md) for actual tests and [zero-cost policy](../cost-management/zero-cost-policy.md) for approval boundaries.
