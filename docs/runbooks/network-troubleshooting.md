# Network troubleshooting

Work source-to-destination: interface/address, route, DNS, listener, NSG/host filter, service identity and return path. Record source/destination/port/timeout and both expected and observed outcome. Use ip addr, ip route, ss, dig, curl with verified TLS and nc on authorized targets. For Azure, inspect effective NSGs/routes first; Network Watcher IP flow verify, next hop, connection troubleshoot and packet capture need permission and cost review. Never open broad internet SSH or disable TLS as a repair.

See [implementation status](../implementation-status.md) for actual tests and [zero-cost policy](../cost-management/zero-cost-policy.md) for approval boundaries.
