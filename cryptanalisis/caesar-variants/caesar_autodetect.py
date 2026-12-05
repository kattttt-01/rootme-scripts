#!/usr/bin/env python3
"""Caesar-variant auto-detection.

Tries several Caesar-style modes and picks the most plausible plaintext using
a chi-squared test against letter frequencies (EN / ES / FR).

Modes:
  fixed     same shift for every letter
  per_char  shift changes by `step` after every letter
  per_word  shift changes by `step` after every word
  per_line  shift changes by `step` after every line

Usage:
  python caesar_autodetect.py cipher.txt
  cat cipher.txt | python caesar_autodetect.py -n 5
"""
import argparse
import re
import sys

FREQ = {
    "en": [8.17, 1.49, 2.78, 4.25, 12.70, 2.23, 2.02, 6.09, 6.97, 0.15, 0.77, 4.03, 2.41,
           6.75, 7.51, 1.93, 0.10, 5.99, 6.33, 9.06, 2.76, 0.98, 2.36, 0.15, 1.97, 0.07],
    "es": [12.53, 1.42, 4.68, 5.86, 13.68, 0.69, 1.01, 0.70, 6.25, 0.44, 0.02, 4.97, 3.15,
           6.71, 8.68, 2.51, 0.88, 6.87, 7.98, 4.63, 3.93, 0.90, 0.01, 0.22, 0.90, 0.52],
    "fr": [7.64, 0.90, 3.26, 3.67, 14.72, 1.07, 0.87, 0.74, 7.53, 0.61, 0.05, 5.46, 2.97,
           7.10, 5.80, 2.52, 1.36, 6.69, 7.95, 7.24, 6.31, 1.84, 0.04, 0.43, 0.13, 0.33],
}


def shift_char(c, k):
    """Shift a letter by k positions, preserving case. Non-letters are untouched."""
    if c.isascii() and c.isalpha():
        base = ord("A") if c.isupper() else ord("a")
        return chr((ord(c) - base + k) % 26 + base)
    return c


def apply_mode(text, mode, base, step):
    if mode == "fixed":
        return "".join(shift_char(c, base) for c in text)

    if mode == "per_char":
        out, idx = [], 0
        for c in text:
            if c.isascii() and c.isalpha():
                out.append(shift_char(c, base + step * idx))
                idx += 1
            else:
                out.append(c)
        return "".join(out)

    if mode == "per_word":
        idx = 0

        def repl(m):
            nonlocal idx
            word = "".join(shift_char(c, base + step * idx) for c in m.group(0))
            idx += 1
            return word

        return re.sub(r"[A-Za-z]+", repl, text)

    if mode == "per_line":
        return "\n".join(
            "".join(shift_char(c, base + step * i) for c in line)
            for i, line in enumerate(text.splitlines())
        )
    raise ValueError(mode)


def chi_squared(text, lang):
    letters = [c.lower() for c in text if c.isascii() and c.isalpha()]
    n = len(letters)
    if n == 0:
        return float("inf")
    counts = [0] * 26
    for c in letters:
        counts[ord(c) - ord("a")] += 1
    return sum((counts[i] - n * FREQ[lang][i] / 100) ** 2 / (n * FREQ[lang][i] / 100)
               for i in range(26))


def index_of_coincidence(text):
    letters = [c.lower() for c in text if c.isascii() and c.isalpha()]
    n = len(letters)
    if n < 2:
        return 0.0
    counts = [letters.count(chr(ord("a") + i)) for i in range(26)]
    return sum(c * (c - 1) for c in counts) / (n * (n - 1))


def analyze(text, top=3):
    results = []
    for mode in ("fixed", "per_char", "per_word", "per_line"):
        steps = (0,) if mode == "fixed" else (1, -1)
        for step in steps:
            for base in range(26):
                candidate = apply_mode(text, mode, base, step)
                for lang in FREQ:
                    results.append((chi_squared(candidate, lang), mode, base, step, lang, candidate))
    results.sort(key=lambda r: r[0])
    return results[:top]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("file", nargs="?", help="ciphertext file (default: stdin)")
    parser.add_argument("-n", "--top", type=int, default=3, help="candidates to show")
    args = parser.parse_args()

    text = open(args.file, encoding="utf-8").read() if args.file else sys.stdin.read()

    ioc = index_of_coincidence(text)
    hint = "close to natural language (monoalphabetic/fixed shift likely)" if ioc > 0.055 \
        else "close to random (progressive or polyalphabetic shift likely)"
    print(f"Index of coincidence: {ioc:.4f} -> {hint}\n")

    for score, mode, base, step, lang, candidate in analyze(text, args.top):
        print(f"[chi2={score:8.1f}] mode={mode} base={base} step={step:+d} lang={lang}")
        print(candidate)
        print("-" * 40)


if __name__ == "__main__":
    main()
