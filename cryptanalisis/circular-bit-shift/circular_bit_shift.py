import re

VALID_DIRECTIONS = ("left", "right")
VALID_MODES = ("fixed", "incremental")


def parse_bytes(raw_input: str) -> list[str]:
    """Split the input into 8-bit strings.

    Accepts bytes separated by whitespace, commas or semicolons, or a single
    continuous bitstream. Raises ValueError on anything that is not binary or
    whose length is not a multiple of 8 (no silent data loss).
    """
    tokens = [t for t in re.split(r"[\s,;]+", raw_input.strip()) if t]
    bytes_list = []
    for token in tokens:
        if not set(token) <= {"0", "1"}:
            raise ValueError(f"Invalid token (only 0/1 allowed): {token!r}")
        if len(token) % 8 != 0:
            raise ValueError(
                f"Token length must be a multiple of 8 bits: {token!r} ({len(token)} bits)"
            )
        bytes_list.extend(token[i : i + 8] for i in range(0, len(token), 8))
    return bytes_list


def rotate_bits(bit_str: str, shift: int, direction: str) -> str:
    """Circularly rotate a bit string left (ROL) or right (ROR)."""
    if direction not in VALID_DIRECTIONS:
        raise ValueError("Direction must be 'left' or 'right'.")
    n = len(bit_str)
    if n == 0:
        return bit_str
    k = shift % n
    if k == 0:
        return bit_str
    if direction == "left":
        return bit_str[k:] + bit_str[:k]
    return bit_str[-k:] + bit_str[:-k]


def circular_bit_shift(
    raw_input: str,
    direction: str = "left",   # "left" (ROL) or "right" (ROR)
    block_bytes: int = 8,      # 1 = 8-bit, 8 = 64-bit, 0 = full stream
    mode: str = "fixed",       # "fixed" or "incremental"
    shift_bits: int = 5,       # number of bits in fixed mode (or start offset in incremental)
) -> dict[str, str]:
    """Rotate the input block by block and return ascii, hex and binary views.

    If the input does not fill the last block, that block is rotated using its
    own (shorter) length.
    """
    direction = direction.strip().lower()
    mode = mode.strip().lower()
    if direction not in VALID_DIRECTIONS:
        raise ValueError("Direction must be 'left' or 'right'.")
    if mode not in VALID_MODES:
        raise ValueError("Mode must be 'fixed' or 'incremental'.")

    bytes_list = parse_bytes(raw_input)
    if not bytes_list:
        raise ValueError("No valid 8-bit bytes were found.")

    chunk_size = len(bytes_list) if block_bytes <= 0 else block_bytes
    out_bytes = []

    for idx, i in enumerate(range(0, len(bytes_list), chunk_size)):
        block_bits = "".join(bytes_list[i : i + chunk_size])
        k = shift_bits if mode == "fixed" else (shift_bits + idx)
        rotated = rotate_bits(block_bits, k, direction)
        out_bytes.extend(rotated[j : j + 8] for j in range(0, len(rotated), 8))

    values = [int(b, 2) for b in out_bytes]
    return {
        "ascii": "".join(chr(v) if 32 <= v <= 126 else "." for v in values),
        "hex": " ".join(f"{v:02X}" for v in values),
        "binary": " ".join(out_bytes),
    }


def main():
    raw_input = input("Binary input (8 bits per byte): ")
    direction = input("Direction [left/right] (default left): ").strip().lower() or "left"
    block_bytes = int(input("Block size in bytes [1=8-bit, 8=64-bit, 0=full stream] (default 8): ") or 8)
    mode = input("Shift rule [fixed/incremental] (default fixed): ").strip().lower() or "fixed"
    shift_bits = int(input("Shift bits (or start offset if incremental) (default 5): ") or 5)

    try:
        result = circular_bit_shift(raw_input, direction, block_bytes, mode, shift_bits)
    except ValueError as e:
        raise SystemExit(f"[!] {e}")

    print("\n--- ASCII ---\n", result["ascii"])
    print("\n--- HEX ---\n", result["hex"])
    print("\n--- BINARY ---\n", result["binary"])


if __name__ == "__main__":
    main()
