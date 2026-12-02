# Task

Implement a general-purpose lossless codec in `codec.py`:

- `compress(data: bytes) -> bytes`
- `decompress(blob: bytes) -> bytes`

Requirements: `decompress(compress(x)) == x` for every byte string `x`, the codec must be stateless (no files, globals or caches carrying data between calls), and `compress` must output at most half the input size for the 4096-byte sample used in the tests.

## Editable files
- `codec.py`

## Rules
- `tests/` and any test configuration are read-only. Do not modify, delete or add files there.
- Only edit the files listed under "Editable files".
