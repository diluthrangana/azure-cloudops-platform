# ADR 003: immutable images and release support

Reviewed 2026-12-21. External container images are pinned by official registry manifest digest in `local-lab/images.lock.json`; ordinary startup does not resolve a mutable tag. The Python dependency lock includes every selected Linux amd64 wheel hash. Locally built application tags refer to source built in this checkout, not an external mutable image.

A support review identified that the initial Prometheus 3.5 and Grafana 12.3 selections were out of support. They were replaced before runtime acceptance by **Prometheus 3.17.0** and **Grafana 13.4.0**, with newly resolved immutable official digests. PostgreSQL 17 and Python 3.12 channels resolve to pinned patch-level image content; runtime versions and scanner outcomes are evidence, not implied by channel names.

Sources: [Prometheus release support](https://prometheus.io/docs/introduction/release-cycle/), [Prometheus releases](https://github.com/prometheus/prometheus/releases), [Grafana support policy](https://grafana.com/docs/grafana/latest/upgrade-guide/when-to-upgrade/), [Grafana 13.4 release](https://grafana.com/blog/grafana-13-4-release-all-the-latest-features/). Pins need periodic vulnerability review and do not guarantee absence of vulnerabilities.

The first Docker downloads were exceptionally slow and hit bounded timeouts. An ignored workspace-only OCI cache was used as a fallback: fetch from the same official HTTPS registry, verify each manifest/config/layer SHA-256, and load the requested Linux amd64 platform through Docker. Nginx and hello-world imports retained their original repository digest. No daemon configuration, TLS verification, host firewall or unrelated images were changed. Generated archives and partial downloads are not repository artifacts.
