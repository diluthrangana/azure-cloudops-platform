# Load balancing choice

HAProxy is **not implemented**. Nginx upstreams provide the local round-robin and passive failover exercise. If active backend removal becomes a requirement, add and test a genuine HAProxy configuration with probes rather than presenting Prometheus observations as active Nginx routing controls.
