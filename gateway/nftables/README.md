# Linux NAT and firewall

The single maintained nftables template lives in the [Ansible role](../../ansible/roles/nat-gateway/templates/acops.nft.j2). It owns only the `inet acops` table and preserves other tables. Loading multiple independent firewall policies can still interact; validate the complete approved guest before enabling it.

Client-to-client forwarding is rejected before state tracking, reviewed HTTPS egress is masqueraded, and WireGuard management is narrowly permitted. No host firewall or network namespace was modified during static validation. This is not the Azure NAT Gateway service. See [routing](../../docs/architecture/network-design.md) and [actual status](../../docs/implementation-status.md).
