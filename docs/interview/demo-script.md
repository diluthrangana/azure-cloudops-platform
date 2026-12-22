# Demonstration script

Only demonstrate from an actually healthy local lab. If startup or a test is blocked, show its real result and the checkpoint instead of presenting a success screenshot. Do not run cloud mutation commands during a portfolio demo.

## Five minutes

1. Explain the business case, two synthetic clients and LKR 0 boundary (30 seconds).
2. Open README/status and the proposed Azure diagram; identify the undeployed Azure scope (45 seconds).
3. Run `make local-health`; open Client A with explicit certificate trust and show live identity/readiness (60 seconds).
4. Show the separate private listener/no DB ports and run `make local-test` (75 seconds).
5. Show real Prometheus/Grafana observations and the latest dated recovery evidence; explain single-host limits (90 seconds).

## Ten minutes

Extend the five-minute sequence with `make local-failover-test`, then `make local-backup` and `make local-restore-test`. Show actual elapsed restoration, complete record comparison and cleanup. Review the disabled Terraform default, one mock policy assertion and the failed-closed cloud boundary. Finish with `make local-down` unless a non-disruptive demo intentionally remains running. Do not expose Grafana passwords, private runtime paths, raw state or account identifiers.

Exact timings are a presentation outline, not a measured benchmark or promise that downloads complete within a demo slot. Pre-pull approved images and recheck health before presenting.
