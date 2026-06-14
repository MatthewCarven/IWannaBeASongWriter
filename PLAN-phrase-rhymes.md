# Plan: multi-word / phrase rhymes

The biggest TODO item, split into sessions so no single sitting balloons.
Status key: [ ] not started · [~] in progress · [x] done

## Phase 1 — phrase as *query* (this session)

Type "buy a car" and get rhymes for the phrase's ending.

**How it works.** Concatenate the per-word pronunciations (cartesian product
across alternates, capped at 8 combos), build a `Rhyme` over the joined
phones, search as normal. The existing last-stressed-vowel anchor does the
right thing for free: `buy a` → `B AY1 AH0` → tail `AY AH`, which
slant-matches `fire` (`AY ER`) — the motivating example.

**Decisions**
- Component words of the phrase are discarded from results ("buy a car"
  shouldn't proudly offer "car").
- A phrase is "known" iff every word is known; unknown-word suggestions point
  at the failing word.
- Strict mode keeps its meaning: hide candidates whose full pronunciation
  equals the whole phrase's (rare but free).

**Touches**: `rhymer/engine.py` (phrase target builder), `selfcheck.py`
(new checks), `build_app.py` JS engine (mirror), rebuild `rhyme_app.html`,
parity check, README note.

## Phase 2 — phrases as *results* ("fire" → "buy a …") (next session(s))

The reverse direction: suggest two-word endings that rhyme with the target.

**Sketch.** For a target tail like `AY ER`, find final words whose tail
matches a *suffix* of it, then prepend a common filler word (from the top-N
frequency list) whose final syllable supplies the missing front, e.g.
`buy` (`AY`) + `a` (`AH`). Needs a small "tail suffix" index plus a curated
filler-word pool; results scored with the existing pair scorer over the
concatenated phones, capped hard for speed. This is genuinely new machinery —
design first, then build, likely 1–2 sessions.

## Phase 3 — UI polish (after phase 2)

Phrase results in their own bucket with why-tooltips, copy-to-clipboard, and
(if the favourites/scratch-pad feature lands) one-click collect.

## Verification, every phase
selfcheck green, JS=Python parity (normal + strict, now + phrase queries),
hard-refresh field test on Pages.
