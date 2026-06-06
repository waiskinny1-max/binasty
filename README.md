# binast — binary-source / binary-AST demo

This project implements a small arithmetic Abstract Syntax Tree (AST) encoder, decoder, validator, dumper, and evaluator.

Important constraint satisfied: **the `src/` tree contains binary payloads only**. There are no readable `.c` or `.h` files under `src/`. The source payloads use the `.bsrc` envelope and are decoded by `build.py` into `build/generated/src/` before compilation.

## Layout

```text
src/common/*.bsrc   binary-encoded C source/header payloads
src/lin/*.bsrc      binary-encoded Linux entry point
src/win/*.bsrc      binary-encoded Windows entry point
src/mac/*.bsrc      binary-encoded macOS entry point
build.py            decoder + build script
fixtures/sample.ast sample binary AST file
```

## Build

```bash
python3 build.py
```

Force a target entry point:

```bash
python3 build.py --platform lin
python3 build.py --platform mac
python3 build.py --platform win
```

Decode without compiling:

```bash
python3 build.py --decode-only
```

Verify that `src/` is binary-only:

```bash
python3 tools/verify_binary_src.py
```

## Usage

```bash
./build/bin/binast encode "1 + 2 * (3 + 4)" out.ast
./build/bin/binast check out.ast
./build/bin/binast dump out.ast
./build/bin/binast eval out.ast
```

Windows output is `build/bin/binast.exe` when built with `--platform win`.

## Binary AST format

All integers are little-endian.

Header, 16 bytes:

```text
4 bytes  magic: "BAST"
2 bytes  version: 1
2 bytes  reserved: 0
4 bytes  node_count
4 bytes  root_node_id
```

Each node record, 20 bytes:

```text
1 byte   tag: 1 NUM, 2 ADD, 3 SUB, 4 MUL, 5 DIV, 6 NEG
1 byte   flags/reserved
2 bytes  reserved
8 bytes  payload A: double bits for NUM, child id for NEG, left id for binary op
8 bytes  payload B: 0 for NUM/NEG, right id for binary op
```

The AST file is a real binary file. `fixtures/sample.ast` is included as a binary sample.
