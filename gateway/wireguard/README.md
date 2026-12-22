# WireGuard templates

The [client template](client.conf.example) has intentionally unusable placeholders and routes only to the tunnel/gateway addresses. The server template and lifecycle are owned by the [Ansible role](../../ansible/roles/wireguard/README.md). Generate each peer key privately outside Git; review one /32 address per peer, allowed services and revocation independently of Entra/SSH identities.

Runtime is **not tested**. Do not point the template at an unrelated server or use an all-internet AllowedIPs route to bypass missing return routing. Follow the [VPN runbook](../../docs/runbooks/vpn-access.md).
