# TODO / ideas

## Where we're up to (saved 2026-06-11, pre-archive)
v0.2.0 is committed locally (`6473603`) but **not pushed**. Built, verified
(selfcheck 16/16, JS=Python parity normal+strict), docs updated.

## Field test (Matthew)
- [ ] `git push`, then hard-refresh the Pages site (1.26 MB HTML caches eagerly).
- [ ] Try the "Hide homophones" chip (search "ate" — eight should vanish).
- [ ] Hover a few results — the tooltip should say *why* it rhymes.
- [ ] Flip the ☀/☾ theme button; reload — choice should stick.
- [ ] Share-test a URL like `?word=songwriter&strict=1` in a fresh tab.

## Next session: pick one
- Multi-word / phrase rhymes — biggest item; plan in steps, likely multi-session.
- Favourites / scratch pad — medium, self-contained.
- Eye-rhyme toggle — medium, engine + UI.

## Yours to run
- [x] `git init` this folder — done (repo live at github.com/MatthewCarven/IWannaBeASongWriter,
      Pages site up). New for this round: **push the v0.2.0 commit** when you're happy.

## Nice-to-haves (engine)
- [ ] Multi-word / phrase rhymes ("fire" ↔ "buy a…", compound endings).
- [x] Optional "strict" mode that hides homophones (different spelling, same sound). *(2026-06-11)*
- [ ] Eye-rhyme toggle (love/move, cat/coat) surfaced as its own bucket.
- [x] Per-result "why" tooltip (show the shared phonemes). *(2026-06-11)*

## Nice-to-haves (web app)
- [ ] Favourites / a scratch pad to collect words while writing.
- [ ] "Add my own word + pronunciation" for slang the dictionary lacks.
- [x] Light/dark theme toggle. *(2026-06-11)*
- [x] Shareable URL state (?word=songwriter). *(2026-06-11, plus &syl= and &strict=)*

## Maybe
- [ ] Package the Python side for `pip install` with an entry-point console script.
- [ ] A proper pytest suite (selfcheck.py is the seed).
- [ ] Syllable/meter helper for a whole line, not just one word.
