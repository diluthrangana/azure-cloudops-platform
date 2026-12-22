#!/usr/bin/env python3
"""Use the established cryptography Fernet API; never print a backup key."""
import argparse
import os
from pathlib import Path
import sys

from cryptography.fernet import Fernet, InvalidToken

parser = argparse.ArgumentParser()
parser.add_argument("operation", choices=["encrypt", "decrypt"])
parser.add_argument("key", type=Path)
args = parser.parse_args()
try:
    key_path = args.key
    if key_path.is_symlink():
        raise ValueError("Unsafe backup key path")
    if not key_path.exists():
        if args.operation != "encrypt":
            raise ValueError("Backup key unavailable")
        descriptor = os.open(key_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(Fernet.generate_key())
    if key_path.stat().st_uid != os.getuid() or key_path.stat().st_mode & 0o077:
        raise ValueError("Unsafe backup key ownership or permissions")
    cipher = Fernet(key_path.read_bytes())
    source = sys.stdin.buffer.read()
    result = cipher.encrypt(source) if args.operation == "encrypt" else cipher.decrypt(source)
    sys.stdout.buffer.write(result)
except (ValueError, OSError, InvalidToken):
    print("FAIL backup encryption/key validation; values withheld", file=sys.stderr)
    sys.exit(1)
