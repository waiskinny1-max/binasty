#!/usr/bin/env python3
"""
Build script for binast.

The src/ tree intentionally contains binary source payloads (*.bsrc), not readable C files.
This script decodes those payloads into build/generated/src/ and then builds the platform target.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import platform as py_platform
import shutil
import struct
import subprocess
import sys
import zlib

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
GEN = ROOT / "build" / "generated"
BIN = ROOT / "build" / "bin"


def decode_bsrc_file(path: Path, out_root: Path) -> Path:
    blob = path.read_bytes()
    if len(blob) < 16 or blob[:4] != b"BSRC":
        raise ValueError(f"not a BSRC payload: {path}")
    version, raw_size, comp_size = struct.unpack("<III", blob[4:16])
    if version != 1:
        raise ValueError(f"unsupported BSRC version in {path}: {version}")
    payload = blob[16:]
    if len(payload) != comp_size:
        raise ValueError(f"corrupt BSRC payload size in {path}")
    raw = zlib.decompress(payload)
    if len(raw) != raw_size:
        raise ValueError(f"corrupt decoded source size in {path}")
    rel = path.relative_to(ROOT)
    decoded_rel = rel.with_suffix("")  # removes .bsrc; src/common/ast.c.bsrc -> src/common/ast.c
    out = out_root / decoded_rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(raw)
    return out


def decode_all() -> list[Path]:
    if GEN.exists():
        shutil.rmtree(GEN)
    decoded: list[Path] = []
    for path in sorted(SRC.rglob("*.bsrc")):
        decoded.append(decode_bsrc_file(path, GEN))
    return decoded


def detect_platform() -> str:
    system = py_platform.system().lower()
    if "windows" in system:
        return "win"
    if "darwin" in system or "mac" in system:
        return "mac"
    return "lin"


def build(platform_name: str) -> Path:
    decode_all()
    BIN.mkdir(parents=True, exist_ok=True)

    common = GEN / "src" / "common"
    platform_dir = GEN / "src" / platform_name
    if not platform_dir.exists():
        raise SystemExit(f"unknown platform '{platform_name}', expected lin/win/mac")

    sources = [str(p) for p in sorted(common.glob("*.c"))]
    sources.append(str(platform_dir / "main.c"))

    exe = BIN / ("binast.exe" if platform_name == "win" else "binast")
    if platform_name == "win" and shutil.which("cl"):
        cmd = ["cl", "/nologo", "/std:c11", "/O2", f"/I{common}", f"/Fe:{exe}"] + sources
    else:
        cc = os.environ.get("CC") or shutil.which("cc") or shutil.which("clang") or shutil.which("gcc")
        if not cc:
            raise SystemExit("no C compiler found; set CC or install cc/clang/gcc")
        cmd = [cc, "-std=c11", "-O2", "-Wall", "-Wextra", "-pedantic", f"-I{common}"] + sources + ["-o", str(exe)]

    print(" ".join(cmd))
    subprocess.check_call(cmd, cwd=str(ROOT))
    return exe


def main() -> int:
    ap = argparse.ArgumentParser(description="Decode binary src payloads and build binast.")
    ap.add_argument("--platform", choices=["lin", "win", "mac"], default=detect_platform())
    ap.add_argument("--decode-only", action="store_true")
    args = ap.parse_args()

    decoded = decode_all()
    print(f"decoded {len(decoded)} binary source payloads into {GEN}")
    if args.decode_only:
        return 0
    exe = build(args.platform)
    print(f"built {exe}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
