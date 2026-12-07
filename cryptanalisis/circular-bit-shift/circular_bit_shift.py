import re


def parse_bytes(raw_input: str) -> list[str]:
    tokens = [t for t in re.split(r"[\s,;]+", raw_input.strip()) if t]
    if len(tokens) == 1 and set(tokens[0]) <= {"0", "1"} and len(tokens[0]) > 8:
        stream = tokens[0]
        return [stream[i : i + 8] for i in range(0, len(stream) - (len(stream) % 8), 8)]

    bytes_list = []
    for token in tokens:
        if set(token) <= {"0", "1"} and len(token) % 8 == 0:
            for i in range(0, len(token), 8):
                bytes_list.append(token[i : i + 8])
    return bytes_list


def rotate_bits(bit_str: str, shift: int, direction: str) -> str:
    n = len(bit_str)
    if n == 0:
        return bit_str
    k = shift % n
    if k == 0:
        return bit_str
    if direction == "left":
        return bit_str[k:] + bit_str[:k]
    if direction == "right":
        return bit_str[-k:] + bit_str[:-k]
    raise ValueError("Direction must be 'left' or 'right'.")


def circular_bit_shift(
    raw_input: str,
    direction: str = "left",   # "left" (ROL) or "right" (ROR)
    block_bytes: int = 8,      # 1 = 8-bit, 8 = 64-bit, 0 = full stream
    mode: str = "fixed",       # "fixed" or "incremental"
    shift_bits: int = 5,       # number of bits in fixed mode (or start offset in incremental)
) -> dict[str, str]:
    bytes_list = parse_bytes(raw_input)
    if not bytes_list:
        raise ValueError("No valid 8-bit bytes were found.")

    chunk_size = len(bytes_list) if block_bytes <= 0 else block_bytes
    out_bytes = []

    for idx, i in enumerate(range(0, len(bytes_list), chunk_size)):
        block_bits = "".join(bytes_list[i : i + chunk_size])
        k = shift_bits if mode == "fixed" else (shift_bits + idx)
        rotated = rotate_bits(block_bits, k, direction)

        for j in range(0, len(rotated), 8):
            out_bytes.append(rotated[j : j + 8])

    ascii_text = "".join(
        chr(int(b, 2)) if 32 <= int(b, 2) <= 126 else "." for b in out_bytes
    )
    hex_text = " ".join(f"{int(b, 2):02X}" for b in out_bytes)

    return {
        "ascii": ascii_text,
        "hex": hex_text,
        "binary": " ".join(out_bytes),
    }


if __name__ == "__main__":
    raw_input = input("Binary input (8 bits per byte): ")
    direction = input("Direction [left/right] (default left): ").strip().lower() or "left"
    block_bytes = int(input("Block size in bytes [1=8-bit, 8=64-bit, 0=full stream] (default 8): ") or 8)
    mode = input("Shift rule [fixed/incremental] (default fixed): ").strip().lower() or "fixed"
    shift_bits = int(input("Shift bits (or start offset if incremental) (default 5): ") or 5)

    result = circular_bit_shift(raw_input, direction, block_bytes, mode, shift_bits)
    print("\n--- ASCII ---\n", result["ascii"])
    print("\n--- HEX ---\n", result["hex"])
    print("\n--- BINARY ---\n", result["binary"])
    print("\n--- ASCII ---\n", res["ascii"])
    print("\n--- HEX ---\n", res["hex"])
    print("\n--- BINARIO ---\n", res["binary"])
