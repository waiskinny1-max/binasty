# Binary details

## `.bsrc` binary source envelope

Files in `src/` are binary source payloads. They are not intended to be read or edited directly.

```text
4 bytes  magic: "BSRC"
4 bytes  envelope version, uint32 little-endian, currently 1
4 bytes  uncompressed UTF-8 source size, uint32 little-endian
4 bytes  compressed payload size, uint32 little-endian
N bytes  zlib-compressed source payload
```

`build.py` decodes these files into `build/generated/src/`.

## `.ast` runtime binary format

Runtime AST files use the `BAST` format described in `README.md`.
