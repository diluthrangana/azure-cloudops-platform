# Local deployment

Run from the existing Ubuntu WSL2 checkout. No Azure account or cloud credentials are needed. First startup downloads digest-pinned images and locked Python wheels; reserve at least 8 GiB free backing-disk space for images, downloads and build overhead, plus 3 GiB available memory. The reviewed Grafana image alone expands to about 2 GB; observed running Grafana memory was about 368 MiB with a 512 MiB limit. Check actual host backing-disk space before downloads. The controller refuses remote Docker endpoints and foreign resources using the same project name.

```bash
make doctor
make local-up
make local-health
make local-test
make local-failover-test
make local-backup
make local-restore-test
make local-report
make local-down
```

Doctor can remain BLOCKED on the missing protected SSH key while the container lab operates. It does not silently count that blocker as a pass.

Keep the Ubuntu terminal open during the demo. During automated Windows-to-WSL validation the distribution's Docker daemon restarted between short-lived invocations and containers stopped; an owned temporary WSL session kept it active for the remaining checks. No WSL, Docker daemon or Windows service setting was changed. After a distribution/daemon restart, rerun `make local-up`; named database volumes preserve synthetic data.

`make local-report` creates private `operations-report.html` and JSON in the runtime directory. Open the HTML locally for a timestamped read-only view of nine service states, client/backend readiness, backup ciphertext checksums and actual monitoring targets. It contains no credentials or record data, and makes no claim that historical tests are currently passing. The public application page remains a live view of the backend handling each request.

Client A: `https://client-a.localhost:8443`. The certificate is self-signed for this local lab, valid seven days, and not installed into any system trust store. Automated requests explicitly trust the generated certificate and verify it. A browser may need a separately reviewed trust/import action. Never bypass TLS verification. A checked curl request in Ubuntu is:

```bash
runtime=$(python3 -c 'import sys; sys.path.insert(0,"scripts"); import lab; print(lab.RUNTIME)')
curl --cacert "$runtime/tls/server.crt" --resolve client-a.localhost:8443:127.0.0.1 https://client-a.localhost:8443/ready
```

Prometheus: `http://127.0.0.1:9090`. Grafana: `http://127.0.0.1:3000`, user `operator`; its generated password remains in the private runtime `secrets/grafana-password` file. Read it privately, not through chat or recorded evidence. Grafana has an automatically provisioned dashboard. Client B has no host port and can be exercised only from the authorized internal path in the tests. HTTP monitoring is loopback-only and unsuitable for public publishing.

The private runtime is under Linux home (`~/.local/share/azurecloudops/<checkout-hash>`), not the Windows-mounted repository. Parent directories are mode 0700. Selected bind-mounted secret files are 0444 so the expressly authorized non-root container UIDs can read them; host access still requires traversing the private parent. Compose secret mounts are not an encrypted secret vault. Synthetic backup files are mode 0600 and encrypted using the established Fernet library before being written. The key remains separately in the same private runtime; off-host key custody/recovery is not implemented. Do not place real data here.

`make local-down` removes this project's containers/networks and preserves volumes, backups and secrets. A deliberate data reset requires `bash scripts/local-reset.sh --confirm DELETE-LOCAL-SYNTHETIC-DATA`. It removes only the lab's Compose volumes. Never run Docker prune. Certificates or lost/mismatched credentials require reviewed regeneration against the retained volumes; startup preserves existing material.

Local bridge networks do not reproduce Azure NSGs, VPN, NVA routing, control-plane RBAC, host availability or cloud billing. See the [status and exact tests](../implementation-status.md).
