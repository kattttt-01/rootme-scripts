# Cryptanalysis

Tools and notes from cryptanalysis practice. Each folder contains a script and a
short write-up of the concepts behind it, focused on methodology rather than
challenge solutions.

## Contents

| Folder | Related challenge | Description |
|--------|-------------------|-------------|
| caesar-variants | [Monoalphabetic substitution - Caesar](https://www.root-me.org/en/Challenges/Cryptanalysis/Monoalphabetic-substitution-Caesar) | Auto-detection of Caesar-style ciphers using IoC and chi-squared scoring |
| circular-bit-shift | [Circular Bit Shift](https://www.root-me.org/en/Challenges/Cryptanalysis/Circular-Bit-Shift) | Bitwise circular rotation (`ROL`/`ROR`) decoder supporting custom block sizes (8-bit, 64-bit, full stream) and fixed/incremental shift rules |
| xorhound | Generic tool (not tied to a single challenge) | Repeating-key XOR solver: recovers the key from known file signatures, a dictionary, per-column frequency analysis and key-leak detection.

## About the challenge links

The links point to the original challenges on [Root-Me](https://www.root-me.org)
as context for why each tool exists. This repository does not include challenge
data, flags or solutions.
