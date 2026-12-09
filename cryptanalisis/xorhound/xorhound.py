import argparse
import os
import re
import sys
from collections import Counter

MAGIC_NUMBERS = {
    'bmp': b'BM',
    'png': b'\x89PNG\r\n\x1a\n',
    'jpg': b'\xff\xd8\xff',
    'gif': b'GIF8',
    'pdf': b'%PDF',
    'zip': b'PK\x03\x04',
    'elf': b'\x7fELF',
    'exe': b'MZ',
}

# Generic dictionary of keys commonly seen in CTFs and wargames
COMMON_KEYS = [
    'secret', 'password', 'admin', 'root', 'flag', 'key', 'ctf',
    'rootme', 'hack', 'xor', 'crypto', 'test', 'hidden', 'image',
    'picture', 'bmp',
]


def xor_bytes(data: bytes, key: bytes) -> bytes:
    """Repeating-key XOR (fast: operates on big integers)."""
    if not data or not key:
        return data
    k = (key * (len(data) // len(key) + 1))[:len(data)]
    return (int.from_bytes(data, 'big') ^ int.from_bytes(k, 'big')).to_bytes(len(data), 'big')


def is_valid_bmp(data: bytes) -> bool:
    """Strict BMP header validation."""
    if len(data) < 14 or data[:2] != b'BM':
        return False
    file_size = int.from_bytes(data[2:6], 'little')
    if file_size not in (0, len(data)):
        return False
    data_offset = int.from_bytes(data[10:14], 'little')
    return 14 <= data_offset <= 1024


def is_valid(data: bytes, ftype: str) -> bool:
    """Check the magic number (plus strict checks for BMP)."""
    if not data.startswith(MAGIC_NUMBERS[ftype]):
        return False
    return is_valid_bmp(data) if ftype == 'bmp' else True


def save_result(data: bytes, key: bytes, ext: str):
    filename = f"decrypted_{key.hex()}.{ext}"
    with open(filename, 'wb') as f:
        f.write(data)
    print(f"  [+] SUCCESS! Saved: {filename} (key: {key!r}, hex: {key.hex()})")


# ---------- Candidate key generators ----------

def gen_header_key(cipher: bytes, ftype: str):
    """Derive the first key bytes from the known file signature."""
    sig = MAGIC_NUMBERS[ftype]
    if len(cipher) >= len(sig):
        yield bytes(c ^ s for c, s in zip(cipher, sig))


def gen_dictionary():
    """Yield dictionary words in lower, upper and capitalized form."""
    for word in COMMON_KEYS:
        for variant in (word, word.upper(), word.capitalize()):
            yield variant.encode()


def gen_frequency(cipher: bytes, maxlen: int):
    """Per-column most frequent byte = key byte (if plaintext has many 0x00)."""
    for length in range(1, maxlen + 1):
        if len(cipher) < length * 2:
            break
        yield bytes(Counter(cipher[j::length]).most_common(1)[0][0] for j in range(length))


def gen_leaks(cipher: bytes, maxlen: int, max_runs: int = 5000):
    """Look for periodic printable runs: the key leaking through zeroed regions."""
    for n, m in enumerate(re.finditer(rb'[\x20-\x7e]{6,}', cipher)):
        if n >= max_runs:
            break
        run, start = m.group(), m.start()
        for p in range(1, min(maxlen, len(run) // 2) + 1):
            if run[:p] == run[p:2 * p]:
                # rotate by position so the key is aligned to index 0
                yield bytes(run[(j - start) % p] for j in range(p))
                break


# ---------- Solver ----------

def solve(cipher: bytes, ftype: str = 'bmp', maxlen: int = 32, verbose: bool = False):
    """Run all attacks in order. Returns (key, plaintext, tried_count)."""
    stages = [
        ("known signature", gen_header_key(cipher, ftype)),
        ("dictionary", gen_dictionary()),
        ("frequency analysis", gen_frequency(cipher, maxlen)),
        ("key leaks", gen_leaks(cipher, maxlen)),
    ]
    seen = set()
    for name, gen in stages:
        if verbose:
            print(f"[*] Trying: {name}...")
        for key in gen:
            if not key or key in seen:
                continue
            seen.add(key)
            plain = xor_bytes(cipher, key)
            if is_valid(plain, ftype):
                return key, plain, len(seen)
    return None, None, len(seen)


# ---------- Main ----------

def main():
    ap = argparse.ArgumentParser(
        description="XOR solver (signature + dictionary + frequency analysis)")
    ap.add_argument('file', help="encrypted file")
    ap.add_argument('--key', '-k', help="known key (text)")
    ap.add_argument('--type', '-t', choices=list(MAGIC_NUMBERS), default='bmp',
                    help="expected file type (default: bmp)")
    ap.add_argument('--maxlen', type=int, default=32, help="maximum key length to try")
    args = ap.parse_args()

    if not os.path.isfile(args.file):
        sys.exit(f"[!] File not found: {args.file}")

    with open(args.file, 'rb') as f:
        cipher = f.read()

    print(f"[*] File: {args.file} ({len(cipher)} bytes)")
    print(f"[*] First bytes: {cipher[:16].hex()}")

    if args.key:
        key = args.key.encode()
        plain = xor_bytes(cipher, key)
        if is_valid(plain, args.type):
            save_result(plain, key, args.type)
            return
        sys.exit("[-] That key does not produce a valid file.")

    key, plain, tried = solve(cipher, args.type, args.maxlen, verbose=True)
    if key is not None:
        save_result(plain, key, args.type)
        return

    print(f"[-] No results after {tried} keys. "
          f"Try another --type, a larger --maxlen, or a manual --key.")
    sys.exit(1)


if __name__ == '__main__':
    main()
