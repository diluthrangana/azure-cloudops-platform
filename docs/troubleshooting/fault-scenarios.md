# Controlled troubleshooting scenarios

Run `make fault-test` only on the owned local lab. Every mutation has a finally cleanup path. Executable means implemented, not passed; dated evidence determines actual results.

| Scenario | Coverage | Injection / root cause | Diagnosis, fix and cleanup |
| --- | --- | --- | --- |
| SSH failure | BLOCKED | Missing/incorrect authorized key or verified host entry | Use ssh -vv privately; confirm tunnel and PermitOpen; repair only the approved key/host policy. |
| Bad route | SKIPPED | Incorrect next hop in a disposable routing lab | Inspect ip route and effective Azure routes; restore reviewed UDR and symmetric return path. |
| DNS failure | EXECUTABLE | Resolve a deliberately absent .invalid name | Observe resolution failure; compare valid service DNS; no resolver mutation is needed. |
| App port unavailable | EXECUTABLE | Stop the owned second app backend | Probe port with timeout, await actual BackendUnavailable firing, restart and wait for readiness. |
| DB connectivity failure | EXECUTABLE | Stop owned db-a | Readiness must become 503 and actual DatabaseUnavailable must fire; restart DB and wait for app readiness. |
| Gateway backend down | EXECUTABLE | Stop both owned A app backends | Public request must fail 502 (upstream error) or 504 (timeout); record the observed status, restart apps and reload proxy if addresses changed. |
| LB backend failure | EXECUTABLE | Stop one owned A backend | Eight successful requests must identify the remaining backend; restart and check redistribution. |
| Inter-client blocked | EXECUTABLE | Attempt actual destination IPs in both directions | Connection must fail before timeout; never add cross-client networks to repair an expected deny. |
| Unauthorized DB access | EXECUTABLE | Probe DB from gateway | Expect port denial; app-to-own-DB must still work. |
| VPN routing failure | BLOCKED | Future disposable authorized WireGuard peer with missing route | Compare handshake and AllowedIPs, inspect return route; restore scoped routes without broadening peers. |
| Outbound failure | SIMULATION | Probe documentation-range external address from internal app | Expected denial demonstrates the test path only; Linux NAT runtime is not claimed. |
| App container failure | EXECUTABLE | Stop owned Client B app | Confirm real stopped state; restart and wait for health. |
| Backup failure | EXECUTABLE | Corrupt a newly generated synthetic archive temporarily | Checksum must reject it; finally restore original archive bytes. |
| Disk-space alert | SIMULATION | Feed low/healthy container-tmp metrics into promtool fixtures | Assert alert trigger and healthy clear case; never fill a disk or claim observed host capacity. |
| App recreation/recovery | EXECUTABLE | Recreate owned app after isolated DB restore | Verify all records and readiness, remove disposable restore database, refresh proxy DNS. |

Use a 2-second connection timeout, 8-second gateway request timeout and bounded service waits. A failed assertion remains FAIL. Unsupported scenarios remain SKIPPED/BLOCKED, with no fabricated evidence. See [status](../implementation-status.md).
