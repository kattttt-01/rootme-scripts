# XOR Hound
 
A Python utility for recovering the repeating key of XOR-encrypted files, combining a known file signature, a dictionary of common keys, per-column frequency analysis and key-leak detection.
 
## Features
 
- **Known-plaintext attack**: derives the first key bytes from the file's magic number (e.g., `BM` for BMP).
- **Dictionary attack**: tries common CTF keys in lowercase, uppercase and capitalized form.
- **Frequency analysis**: assumes `0x00` is the most common plaintext byte (typical for uncompressed BMPs) and recovers each key byte per column (`0x00 ^ k = k`).
- **Key-leak detection**: finds periodic printable runs in the ciphertext, where the key leaks through zeroed regions.
- **Multiple file types**: `bmp`, `png`, `jpg`, `gif`, `pdf`, `zip`, `elf`, `exe`.
- **Strict validation**: every candidate is checked by signature; BMP headers get extra checks (file size, data offset).
- **Fast**: XOR is computed with big integers, no byte-by-byte loops.
 
## Requirements
 
- Python 3.6+ (standard library only, no external dependencies).
 
## Usage
 
### 1. Command-Line Mode
 
```bash
python3 xorhound.py <encrypted_file> [--key KEY] [--type TYPE] [--maxlen N]
```
 
Examples:
 
```bash
# Automatic attack, expecting a BMP
python3 xorhound.py challenge.bin
 
# Expecting a PNG, with longer keys
python3 xorhound.py challenge.bin --type png --maxlen 64
 
# Decrypt with a known key
python3 xorhound.py challenge.bin --key mysecret --type bmp
```
 
The decrypted file is saved in the current directory as `decrypted_<key-hex>.<type>`.
 
Example output:
 
```
[*] File: challenge.bin (4854 bytes)
[*] First bytes: 2f348577637265746d79456563724d74
[*] Trying: known signature...
[*] Trying: dictionary...
[*] Trying: frequency analysis...
  [+] SUCCESS! Saved: decrypted_6d79736563726574.bmp (key: b'mysecret', hex: 6d79736563726574)
```
 
### 2. Imported as a Python Module
 
```python
from xorhound import solve
 
with open("challenge.bin", "rb") as f:
    cipher = f.read()
 
key, plain, tried = solve(cipher, ftype="bmp", maxlen=32)
 
if key:
    print(key)                  # b'mysecret'
    print(key.hex())            # 6d79736563726574
    open("output.bmp", "wb").write(plain)
else:
    print(f"No key found after {tried} candidates")
```
 
## Parameters for `solve`
 
| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `cipher` | `bytes` | — | Encrypted data. |
| `ftype` | `str` | `"bmp"` | Expected file type (`"bmp"`, `"png"`, `"jpg"`, `"gif"`, `"pdf"`, `"zip"`, `"elf"`, `"exe"`). |
| `maxlen` | `int` | `32` | Maximum key length to try in the frequency and leak attacks. |
| `verbose` | `bool` | `False` | Print the attack stage being run. |
 
Returns a tuple `(key, plaintext, tried_count)`. `key` and `plaintext` are `None` if no valid key was found.
 
## Command-Line Options
 
| Option | Description | Default |
| :--- | :--- | :--- |
| `file` | Path to the encrypted file. | required |
| `-k`, `--key` | Known key (text). Skips all attacks. | none |
| `-t`, `--type` | Expected file type. | `bmp` |
| `--maxlen` | Maximum key length to try. | `32` |
 
## Limitations
 
- Only **repeating-key XOR** is supported.
- Frequency analysis works best when the plaintext has many `0x00` bytes. It will not help with compressed formats (PNG, JPG, ZIP) unless the signature or dictionary attack succeeds.
- Keys longer than `maxlen` will not be found automatically.
 
## Roadmap
 
Planned improvements and ideas for future updates:
 
- [ ] **Key length detection**: estimate the key size with normalized Hamming distance and Index of Coincidence instead of brute-forcing every length.
- [ ] **Text mode**: score candidates by English/printable-ASCII frequency to crack XOR-encrypted plain text (not only files with a known signature).
- [ ] **Custom wordlists**: `--wordlist FILE` option to load external dictionaries (e.g., `rockyou.txt`).
- [ ] **Flexible input/output**: accept hex and Base64 input, and add `--output` to choose the destination file.
- [ ] **Known plaintext at any offset**: `--crib TEXT --offset N` to supply known bytes beyond the file header.
- [ ] **More file types**: `gz`, `7z`, `rar`, `wav`, `mp3`, `sqlite`, `docx/xlsx` (ZIP-based) and deeper header validation (PNG chunks, JPG markers).
- [ ] **Other XOR variants**: single-byte brute force, rolling/incrementing key, and key + position XOR.
- [ ] **Performance**: multiprocessing for large dictionaries and key spaces.
- [ ] **Packaging**: installable via `pip` with a `xorhound` console command.
- [ ] **Quality**: unit tests (`pytest`) and CI with GitHub Actions.
 
Contributions and suggestions are welcome: feel free to open an issue.
 
## Changelog
 
### v1.0.0
- Initial release.
- Known-signature, dictionary, frequency analysis and key-leak attacks.
- Support for `bmp`, `png`, `jpg`, `gif`, `pdf`, `zip`, `elf` and `exe`.
- Command-line interface and importable `solve()` function.
 
## Disclaimer
 
For educational purposes, CTFs and authorized security testing only.
