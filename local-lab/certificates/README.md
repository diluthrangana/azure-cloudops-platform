# Local certificate handling

No key or certificate is stored here. `scripts/lab.py` creates a seven-day local certificate and private key in the protected Linux-home runtime, preserving existing files. Tests use the public certificate as an explicit trust anchor; no insecure TLS flags or global trust-store changes occur. Review renewal before expiry; never commit generated material.
