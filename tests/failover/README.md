# Failover checks

`make local-failover-test` checks both backend identities, stops only the owned first Client A app, requires eight healthy responses from the other, and restarts the original in a finally block. This proves only local backend redistribution when executed successfully, not host/zone HA.
