# Caesar variants: auto-detection

A small tool that tries several Caesar-style ciphers on a ciphertext and ranks the most plausible plaintexts. Built while practicing cryptanalysis.

This is educational material. No challenge data, flags or solutions are included.

## The problem

A classic Caesar cipher shifts every letter by a fixed amount, so there are only 26 possible keys. Variants make the shift change as the text goes on, which breaks simple frequency analysis because each letter no longer maps to a single other letter.

The variants covered here:

| Mode       | Behavior                                         |
|------------|--------------------------------------------------|
| `fixed`    | Same shift for every letter                      |
| `per_char` | Shift changes by `step` after every letter       |
| `per_word` | Shift changes by `step` after every word         |
| `per_line` | Shift changes by `step` after every line         |

`step` is `+1` or `-1`, so the tool covers both directions without knowing in advance which one was used.

## Approach

### 1. Index of Coincidence (IoC)

The IoC is the probability that two letters picked at random from the text are the same.

- Natural-language text gives roughly **0.065 to 0.078** (English about 0.066, Spanish about 0.075, French about 0.078).
- Random text gives about **0.038** (1/26).

A fixed shift only relabels letters, so the IoC stays high. A progressive shift flattens the distribution, so the IoC drops toward random. That makes it a quick first hint about which family of cipher you are facing.

### 2. Brute force over the search space

The search space is tiny: 4 modes, 2 directions for the progressive ones, and 26 starting shifts. That is only a few hundred candidates, evaluated in milliseconds.

### 3. Scoring with chi-squared

Each candidate is compared against the expected letter frequencies of English, Spanish and French:

```
chi2 = sum( (observed - expected)^2 / expected )   over a..z
```

The lower the value, the closer the letter distribution is to the language. The best candidate reveals the mode, the starting shift, the direction and the likely language at once.

I used letter frequencies instead of a word list because a word list tends to be tuned to one specific text and does not generalize.

## Usage

```bash
python caesar_autodetect.py cipher.txt
cat cipher.txt | python caesar_autodetect.py -n 5
```

Output: IoC with an interpretation, then the top candidates with their mode, base shift, step and language.

## Limitations

- Only handles ASCII letters. Accents and other characters pass through unchanged.
- Does not break Vigenere or general monoalphabetic substitution.
- Very short ciphertexts do not have enough letters for chi-squared to be reliable, so the top result can be wrong. Check the top few candidates.
- Assumes the plaintext is in English, Spanish or French. Adding a language only needs a new frequency table.

## What I learned

- Why the IoC is a useful quick test before trying anything else.
- That a small search space plus a good scoring function beats guessing by hand.
- How a scoring function biased toward one specific text (like a hardcoded word list) fails on any other input.

## Possible improvements

- Score with bigrams or trigrams for more reliable results on short texts.
- Add Vigenere key-length detection with the Kasiski examination or IoC by column.
- Support extra alphabets and accented characters.
