#!/usr/bin/env python3
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
bad = []
for p in (root / "src").rglob("*"):
    if p.is_file():
        data = p.read_bytes()
        if not p.name.endswith(".bsrc") or not data.startswith(b"BSRC"):
            bad.append(str(p.relative_to(root)))
if bad:
    print("non-binary-source files found inside src/:")
    print("\n".join(bad))
    sys.exit(1)
print("ok: every file inside src/ is a BSRC binary payload")
