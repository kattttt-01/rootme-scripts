# Circular Bit Shift (`circular_bit_shift.py`)

A Python utility for analyzing and decoding 8-bit binary sequences using circular bit rotations (`ROL` / `ROR`), supporting single-byte blocks, multi-byte blocks (e.g., 64-bit chunks), or the entire continuous bitstream.

## Features

- **Flexible input parsing**: accepts 8-bit bytes separated by spaces, commas, newlines, or as a continuous binary stream.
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
