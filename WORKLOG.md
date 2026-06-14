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

## 2026-06-11 — Quick wins bundle (v0.2.0)

Matthew ran his part: repo initialised, pushed, Pages live and verified loading.
This session shipped four small features (his pick over starting multi-word rhymes):

**Shipped**
- **Strict mode / hide homophones.** Engine: `search(..., strict=True)` skips
  candidates whose stress-stripped pronunciation equals the query's (ate/eight).
  CLI: `--strict`. App: "Hide homophones" chip (filters at render, so toggling
  is instant — no re-search).
- **Per-result "why" tooltip.** Each result chip's hover title now explains the
  match: shared rhyme tail for perfect, both tails for slant, shared vowel /
  consonants / loose ending for the rest, plus a homophone marker.
- **Light/dark theme toggle.** ☀/☾ button; light palette via
  `html[data-theme=light]` CSS vars; default follows `prefers-color-scheme`;
  choice persists in localStorage. Hardcoded gradient colors moved to vars.
- **Shareable URLs.** `?word=…&syl=…&strict=1` read on boot, kept current via
  `history.replaceState` as you search/filter.

**Verification**
- selfcheck.py grew to 16 checks (3 new strict-mode cases) — all pass.
- JS↔Python parity re-run under Node 22: 12 words × 5 categories × (normal +
  strict) — identical word lists. Homophone flag confirmed (eight in ate's
  perfect normally, gone in strict).

**Gotcha confirmed again**
- The editor-file-tool ↔ bash mount desync bit hard: after a series of editor
  edits, bash saw build_app.py *truncated mid-file* (unterminated triple-quote)
  and it never converged. Rewriting the whole file via bash heredoc fixed it
  instantly. Rule of thumb going forward: **author .py files via heredoc, use
  the editor only for docs.**

**Yours to run**
- Push the v0.2.0 commit, then hard-refresh the Pages site (the HTML is ~1.26 MB,
  browsers cache it eagerly).

## 2026-06-13 — v0.2.0 pushed

- Matthew pushed; verified main == origin/main. Field-test checklist remains.
- Found a stale `.git/index.lock` (dated Jun 12) the sandbox can't delete
  ("Operation not permitted") — blocks commits. Handed the `del` command to
  Matthew (see TODO "Yours to run"). Doc updates this session are therefore
  uncommitted until the lock is cleared.
- Untracked `Claude.md` sits in the repo root — decide whether to commit or
  gitignore it next session.

## 2026-06-13 (later) — Phrase rhymes, phase 1 (v0.3.0)

Matthew picked **multi-word / phrase rhymes** as the next feature. Wrote the
phased plan (PLAN-phrase-rhymes.md) and shipped phase 1: phrases as *queries*.

**Shipped**
- `engine.py`: `_target_rhymes` concatenates per-word pronunciations
  (cartesian product capped at `MAX_PHRASE_COMBOS = 8`) and reuses the
  last-stressed-vowel anchor — "buy a" → B AY1 AH0 → tail AY AH, which
  slant-matches "fire" exactly as hoped. Component words are discarded from
  results ("buy a car" won't suggest "car"). New helpers `known()` (phrase
  aware) and `unknown_tokens()`.
- `cli.py`: quoted-phrase support, names the unknown word on failure.
- `build_app.py` JS mirror: `targetDecomps()`, same cap, same discard;
  placeholder + hint + unknown-word message updated. Rebuilt `index.html`.
- `selfcheck.py`: 16 → 22 checks (phrase cases incl. "see the light" →
  satellite, which the depth bonus surfaces beautifully). **22/22 green.**
- Parity harness (node, /tmp): Python vs JS identical across 11 queries ×
  normal/strict × 5 buckets, phrases included. **PARITY OK.**

**Notes**
- Edited `build_app.py` via in-bash python string replacement (not the editor
  file-tool) per the stale-mount rule; engine/cli/selfcheck via heredoc.
- Commit pending the stale `.git/index.lock` removal (see "Yours to run").
