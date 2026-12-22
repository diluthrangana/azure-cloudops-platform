# Troubleshooting runbook

**Status:** diagnostic design only; not exercised against a local or Azure deployment. Commands below are future read-only inspection examples for an authorized Linux lab, not Phase 01 setup steps.

## Triage

Record the symptom, time, synthetic client alias, environment, affected path, and most recent change. Determine whether the issue affects one client, shared hub services, access, or all workloads. Check known cost/credit expiry or service suspension privately before assuming a network fault.

Capture only necessary evidence and keep raw output private. Do not paste account identifiers, keys, peer endpoints, credentials, state, or client data into issues. Do not open SSH to the internet, disable TLS/host-key verification, or add broad allow rules as a shortcut.

## Diagnose from source to destination

1. Confirm source identity, destination name/address, protocol, port, and expected permission.
2. Verify DNS and source routing; then check peering, effective Azure routes, NSGs, host firewall, and destination listener.
3. Check the return route separately, especially through WireGuard or NAT.
4. Inspect the service, its dependencies, and recent configuration changes.
5. Compare against the intended traffic matrix; repeat both an allowed and a denied path after any approved fix.

| Symptom | Inspect | Likely decision points |
| --- | --- | --- |
| WireGuard cannot connect | Endpoint resolution, allowed source range, UDP reachability, peer key pairing, handshake time | Wrong endpoint/key, blocked UDP, clock/network issue; do not print private configuration |
| VPN works but SSH fails | Tunnel `AllowedIPs`, jump-host listener, source-specific NSG/firewall rule, return route to tunnel pool | Missing return route, wrong authorized peer/source, stale verified host key |
| Jump host works but workload SSH fails | Jump-to-client permissions, workload routes/listener, account/key assignment | Wrong client authorization, wrong private IP, hardening mismatch |
| Application gives 502/504 | Nginx config/upstream name, selected port, backend listener, firewall, health | Unreachable/unhealthy upstream or protocol mismatch |
| Database connection fails | Same-client source, chosen engine port, listener binding, authentication | Network permission and database authorization are separate checks |
| Outbound connection fails | Spoke default UDR, NAT NIC/OS forwarding, SNAT/forward rules, public IP, DNS | Missing NAT stage, denied dependency, route loop, exhausted host resources |
| Cross-client access succeeds | NSG priority/defaults, peering, host firewall, appliance forwarding, Docker rules | Isolation failure: contain and investigate before further hosting |
| Dashboard/exporter unavailable | Private route, VPN return path, listener, scrape target, credentials | Network path, service state, target configuration, authentication |
| Disk full or service unstable | Disk usage/inodes, memory, logs, retention, restart history | Log/metric growth, undersized lab, failed mount; do not delete data blindly |
| Azure operation denied | Intended tenant/account privately, RBAC scope, federated subject/environment | Missing permission or trust mismatch; do not grant broad Owner access |

## Future Linux inspection examples

Run only on the intended authorized host. Tool availability and service names must be verified during implementation. Output may still be sensitive.

```bash
ip address show
ip route show
ss -lntup
df -h
free -m
systemctl --failed
```

Where installed, an operator can inspect `wg show` for peer/handshake metadata, `nft list ruleset` for host rules, `nginx -t` for syntax, and `docker compose ps` for workload state. Some inspections need scoped privilege. WireGuard metadata and firewall output must stay private until sanitized. Do not use commands that dump private WireGuard configuration or expanded environment secrets into evidence.

For Azure, review effective routes, effective security rules, peering state, NIC IP forwarding, VM power state, and relevant activity records using authorized read-only access. Network Watcher diagnostics, packet capture, and log collection need a feature-specific cost and data-handling review before activation; they are not enabled in Phase 01.

## Recovery from an incident

Prefer the smallest reviewed corrective change. A restart, route change, rollback, or resource deletion can disrupt other clients; use the relevant change approval and recovery procedure. If a secret may be exposed, follow [SECURITY.md](../../SECURITY.md). If data integrity is affected, use [disaster recovery](disaster-recovery.md).

After resolution, record the observed cause, change, actual verification, residual risks, and any cost impact. Label inconclusive findings and skipped tests explicitly. Do not fabricate screenshots or claim resolution solely because the symptom temporarily disappears.
