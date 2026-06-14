# TODO / ideas

## Where we're up to (updated 2026-06-13)
v0.2.0 **pushed** — origin/main up to date. Field test of the new features
below; then pick the next feature.

## Field test (Matthew)
- [x] `git push`, then hard-refresh the Pages site (1.26 MB HTML caches eagerly). *(2026-06-13)*
- [ ] Try the "Hide homophones" chip (search "ate" — eight should vanish).
- [ ] Hover a few results — the tooltip should say *why* it rhymes.
- [ ] Flip the ☀/☾ theme button; reload — choice should stick.
- [ ] Share-test a URL like `?word=songwriter&strict=1` in a fresh tab.

## Next session: pick one
- Multi-word / phrase rhymes **phase 2** — phrases as *results* ("fire" → "buy a…").
  Plan in PLAN-phrase-rhymes.md. (Phase 1 — phrase as *query* — done 2026-06-13.)
- Favourites / scratch pad — medium, self-contained.
- Eye-rhyme toggle — medium, engine + UI.

## Yours to run
- [x] `git init` this folder — done (repo live at github.com/MatthewCarven/IWannaBeASongWriter,
      Pages site up).
- [x] Push the v0.2.0 commit. *(2026-06-13)*
- [ ] Delete the stale lock so Claude can commit again:
      `del "C:\Users\Admin\Desktop\-=Programming=-\IWannaBeASongWriter\IWannaBeASongWriter\.git\index.lock"`

## Nice-to-haves (engine)
- [~] Multi-word / phrase rhymes — phase 1 (phrase as query: "buy a car" → guitar)
      done *(2026-06-13)*; phase 2 (phrases as results: "fire" → "buy a…") and
      phase 3 (UI polish) remain — see PLAN-phrase-rhymes.md.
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
