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
    raise ValueError("La dirección debe ser 'left' o 'right'")


def circular_bit_shift(
    raw_input: str,
    direction: str = "left",   # "left" (ROL) o "right" (ROR)
    block_bytes: int = 8,      # 1 = 8 bits, 8 = 64 bits, 0 = flujo completo
    mode: str = "fixed",       # "fixed" o "incremental"
    shift_bits: int = 5,       # nº de bits en modo fijo (o inicio en incremental)
) -> dict:
    bytes_list = parse_bytes(raw_input)
    if not bytes_list:
        raise ValueError("No se encontraron bytes válidos de 8 bits.")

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
    entrada = input("Cadena de bytes (8 bits por byte): ")
    direccion = input("Dirección [left/right] (defecto left): ").strip().lower() or "left"
    bloque = int(input("Tamaño de bloque en bytes [1=8b, 8=64b, 0=todo] (defecto 8): ") or 8)
    modo = input("Regla [fixed/incremental] (defecto fixed): ").strip().lower() or "fixed"
    bits = int(input("Número de bits (o inicio si es incremental) (defecto 5): ") or 5)

    res = circular_bit_shift(entrada, direccion, bloque, modo, bits)
    print("\n--- ASCII ---\n", res["ascii"])
    print("\n--- HEX ---\n", res["hex"])
    print("\n--- BINARIO ---\n", res["binary"])
