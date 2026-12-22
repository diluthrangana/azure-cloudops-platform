# Threat model

| Threat | Local mitigation | Residual risk / next verification |
| --- | --- | --- |
| Public Host/path/header selects private client | Separate proxy process/networks; strict public host; private listener unpublished | Test malformed/forwarded hosts; Azure guest listener/NSG test still required |
| Compromised app reaches other client/DB | Separate app/data networks; no forwarding capabilities; per-client DB credentials | Same kernel and trusted Docker operator can bypass; test actual destination IPs |
| App changes DB schema or reads privileged roles | Dedicated SELECT/INSERT role; no superuser credential in app | No real customer data; add authenticated API before any public real deployment |
| Gateway reaches DB directly | Gateway belongs only to its frontend network | Multi-homed monitoring is trusted and must not become an open proxy |
| Secrets leak through logs/Git | Private runtime, narrow mounts, structured logs, heuristic/Gitleaks review | Ignore rules alone cannot detect arbitrary secrets; raw outputs stay private |
| Cloud charge triggered by automation | All mutation wrappers refuse; no cloud tokens; inactive manual workflows | Direct external CLI bypass remains possible; real billing safeguards still mandatory |
| Lost/corrupted backup | Timestamped compressed dump, checksum, disposable restore | Local archives are encrypted, but host loss loses co-located backup/key; independent copies not implemented |
| Dependency compromise | Digest-pinned images, hashed Python wheels, pinned actions, official sources | Pins do not remediate vulnerabilities; periodic advisory/image review needed |
| Excessive privilege on personal machine | No privileged lab container, no Docker socket mount, no host-hardening playbook execution | Docker group already grants substantial host authority |

This is a local educational threat model, not certification or penetration testing of a third party.
