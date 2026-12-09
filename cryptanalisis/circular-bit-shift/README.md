# Circular Bit Shift
 
A Python utility for analyzing and decoding 8-bit binary sequences using circular bit rotations (`ROL` / `ROR`), supporting single-byte blocks, multi-byte blocks (e.g., 64-bit chunks), or the entire continuous bitstream.
 
## Features
 
- **Flexible input parsing**: accepts 8-bit bytes separated by spaces, commas, semicolons, newlines, or as a continuous binary stream.
- **Strict validation**: invalid characters or lengths that are not a multiple of 8 raise a clear error instead of being silently dropped.
- **Configurable direction**: circular bit rotation to the left (`left` / `ROL`) or right (`right` / `ROR`).
- **Custom block size**:
  - `1` byte (8 bits): independent per-byte rotation.
  - `8` bytes (64 bits): rotation across byte boundaries within 64-bit blocks.
  - `0`: circular rotation across the entire concatenated bitstream.
  - Any integer `N` for `N`-byte blocks.
- **Shift rules**:
  - `fixed`: constant *k*-bit rotation per block.
  - `incremental`: progressive rotation (`k`, `k+1`, `k+2`...) for each consecutive byte or block.
- **Multiple output formats**: printable ASCII, hexadecimal, and binary.
 
## Requirements
 
- Python 3.9+ (standard library only, no external dependencies).
 
## Usage
 
### 1. Interactive CLI Mode
 
```bash
python3 circular_bit_shift.py
```
 
The script will prompt you for:
1. Input binary string (8 bits per byte).
2. Direction (`left` or `right`).
3. Block size in bytes (`1`, `8`, `0`, etc.).
4. Shift rule (`fixed` or `incremental`).
5. Number of bits to shift (or starting offset in incremental mode).
 
Example output:
 
```
--- ASCII ---
 Hello, a
 
--- HEX ---
 48 65 6C 6C 6F 2C 20 61
 
--- BINARY ---
 01001000 01100101 01101100 01101100 01101111 00101100 00100000 01100001
```
 
### 2. Imported as a Python Module
 
```python
from circular_bit_shift import circular_bit_shift
 
raw_data = "00001010 01000011 00101011 01100011 01100011 01111001 01100001 00000011"
 
result = circular_bit_shift(
    raw_input=raw_data,
    direction="left",
    block_bytes=8,   # 64-bit blocks
    mode="fixed",
    shift_bits=5,
)
 
print(result["ascii"])
print(result["hex"])
print(result["binary"])
```
 
## Parameters for `circular_bit_shift`
 
| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `raw_input` | `str` | — | Input binary sequence (multiples of 8 bits). |
| `direction` | `str` | `"left"` | Rotation direction (`"left"` or `"right"`). |
| `block_bytes` | `int` | `8` | Bytes per block (`1` = 8-bit, `8` = 64-bit, `0` = full stream). |
| `mode` | `str` | `"fixed"` | Shift rule (`"fixed"` or `"incremental"`). |
| `shift_bits` | `int` | `5` | Number of bits to rotate (or starting shift when `"incremental"`). |
 
Returns a `dict` with the keys `ascii`, `hex` and `binary`. Raises `ValueError` on invalid input, direction or mode.
 
## Limitations
 
- If the input does not fill the last block, that block is rotated using its own (shorter) length.
- With `block_bytes=0` (full stream) there is a single block, so `fixed` and `incremental` give the same result.
- In `ascii` output, non-printable bytes (outside 32-126) are shown as `.`; use `hex` or `binary` for the exact values.
- Only 8-bit groups are supported as input (no `0x` hex or Base64 input yet).
 
## Roadmap
 
Planned improvements and ideas for future updates:
 
- [ ] **Brute-force mode**: try every combination of direction, block size (1, 2, 4, 8, 16, full stream), mode and shift (0-63), and rank results by how "readable" they are (printable ratio, English letter frequency, common words).
- [ ] **Command-line arguments**: `argparse` support (`--direction`, `--block`, `--mode`, `--shift`, `--input`) alongside the interactive mode, so it can be used in scripts and pipes.
- [ ] **File input/output**: `--file` to read the input from a file and `--output` to save the result.
- [ ] **More input formats**: hexadecimal (`0x48 65`), Base64 and plain text as input.
- [ ] **Smart ASCII output**: option to show non-printable bytes as escapes (`\x0a`) or to decode as UTF-8 / Latin-1.
- [ ] **Bit-order options**: LSB-first / MSB-first reading and bit reversal per byte.
- [ ] **More transformations**: combine rotation with XOR, NOT, byte reversal and byte-wise add/sub, in a configurable pipeline.
- [ ] **Per-block custom shifts**: a list of shifts or a step other than `+1` in incremental mode (e.g., `k`, `k+2`, `k+4`).
- [ ] **Decode helper**: `--inverse` flag to automatically undo a given rotation configuration.
- [ ] **Quality**: unit tests (`pytest`, including round-trip ROL/ROR checks) and CI with GitHub Actions.
- [ ] **Packaging**: installable via `pip` with a `circular-bit-shift` console command.
 
Contributions and suggestions are welcome: feel free to open an issue.
 
## Changelog
 
### v1.1.0
- Strict input parsing: invalid tokens or lengths now raise `ValueError` instead of being silently ignored.
- Direction and mode are validated up front (previously `direction` was ignored with a shift of 0, and any unknown `mode` behaved as `incremental`).
- Direction and mode are case-insensitive.
- Fixed `NameError` in the CLI caused by duplicated prints using an undefined variable.
- Clear error message on invalid input instead of a traceback.
- Added docstrings.
 
### v1.0.0
- Initial release.
 
## Disclaimer
 
For educational purposes and CTFs only. Please do not publish solutions or flags of active challenges.
 

For educational purposes and CTFs only.
