# Worklog

## 2026-06-09 — Project kickoff (v0.1.0)

First session. Built the whole thing from an empty folder.

**Shipped**
- `rhymer/` package (stdlib only): `phonetics.py`, `builder.py`, `engine.py`, `cli.py`.
- `rhyme.py` CLI entry, `selfcheck.py` (13 checks, all green).
- `build_app.py` → `rhyme_app.html`: self-contained offline web app, dictionary
  baked in as gzip+base64 (~1.26 MB), decompressed in-browser via DecompressionStream.
- Downloaded data: CMU Pronouncing Dictionary (135,166 entries / 126,052 unique
  words) and google-10000-english frequency list, cached in `data/`.

**Key design decisions**
- Rhyme anchor = **last stressed vowel by position** (primary OR secondary), not
  "prefer primary". Compounds rhyme on their end: `songwriter` → `-writer` (AY T ER),
  not the earlier `AO1`. This was the first real bug found and fixed.
- Five buckets: perfect / slant / assonance / consonance / loose, scored with a
  rough vowel-space distance + consonant-family similarity so slant rhymes rank.
- Slant uses the **stressed-syllable coda** (consonants right after the rhyme
  vowel), not the word-final coda — otherwise `by`/`my` looked like slant rhymes
  of `songwriter` instead of assonance.
- Perfect-rhyme depth counts shared **syllables**, not phonemes, so homophones
  and onset coincidences (`cat`/`catt`) don't float above real rhymes (`cat`/`hat`).
- Common words rank first within a bucket (frequency list), ties break toward the
  query's syllable count.

**Verification**
- Extracted the shipped JS engine and ran it under Node against the same data;
  it produced **identical** top results to the Python engine across 10 varied
  words × 5 categories. Embedded blob confirmed to gunzip to all 135,166 lines.
  Full script parses clean.

**Gotcha for next time**
- The editor file-tool and the bash mount can fall **out of sync** briefly — an
  edit showed correct via `grep` but the running Python imported stale/truncated
  bytecode, and once a file was seen half-written (`if isin…`). Fix that worked:
  author code files via bash heredoc (consistent for the interpreter), delete
  `__pycache__` before each run, and run with `python3 -B`.

**Not done by me (yours to run)**
- This isn't a git repo yet. If you want history, `git init` it — see TODO.

## 2026-06-09 — GitHub Pages prep

- Renamed the app to `index.html` so a Pages site loads it at the root URL.
  `rhyme_app.html` overwritten as a 218-byte redirect to `index.html`.
- Added `.nojekyll` (serve files untouched) and `.gitignore` (`__pycache__`, `*.pyc`).
- Re-verified JS↔Python parity against the new `index.html` (12 words, all match).
- README: added a "Host it on GitHub Pages" section. Corrected the common myth —
  Pages runs custom JS fine; only the repo file viewer renders HTML as text.
- `git init` + push + enabling Pages remain yours to run.
