# TODO / ideas

## Where we're up to (updated 2026-08-01)
v0.4.0 built and verified — punctuation-tolerant queries, real "did you mean",
and teach-it-a-word. selfcheck 41/41, parity 362/362, headless UI test green.
Commit is in; **push is yours**.

## Field test (Matthew)
- [ ] `git push`, then hard-refresh the Pages site (1.28 MB HTML caches eagerly).
- [ ] Paste something with punctuation — `fire,` / `Café` / `heart-break` / `“fire”`.
- [ ] Misspell something — `luv`, `gitar`, `sonwriter` — and click a suggestion.
- [ ] Teach it a word: search a word it lacks, then e.g. `sus = suss`,
      `rizz = /R IH1 Z/`. Check the ★ shows up in later searches and survives a reload.
- [ ] Still-outstanding from v0.2.0: hover a result for the why-tooltip;
      flip ☀/☾ and reload; share a URL like `?word=songwriter&strict=1`.

## Next session: pick one
- Multi-word / phrase rhymes **phase 2** — phrases as *results* ("fire" → "buy a…").
  Plan in PLAN-phrase-rhymes.md. (Phase 1 — phrase as *query* — done 2026-06-13.)
- Favourites / scratch pad — collect words while writing. Medium, self-contained.
- Eye-rhyme toggle — medium, engine + UI.
- CI: run `selfcheck.py` + `parity.py` on push via GitHub Actions, so drift
  between the Python and JS engines can never reach the live site.
- Line-level meter helper — stress pattern for a whole line, not just one word.

## Yours to run
- [x] `git init` this folder — done (repo live at github.com/MatthewCarven/IWannaBeASongWriter,
      Pages site up).
- [x] Push the v0.2.0 commit. *(2026-06-13)*
- [x] Stale `.git/index.lock` cleared — moved out of `.git/` this session, commits work again.
- [ ] Push the v0.4.0 commit.
- [ ] Delete the `_to_delete/` folder at the project root — it holds the dead git
      lock files the sandbox can't unlink:
      `rmdir /s /q "C:\Users\Admin\Desktop\-=Programming=-\IWannaBeASongWriter\IWannaBeASongWriter\_to_delete"`

## Nice-to-haves (engine)
- [~] Multi-word / phrase rhymes — phase 1 (phrase as query: "buy a car" → guitar)
      done *(2026-06-13)*; phase 2 (phrases as results: "fire" → "buy a…") and
      phase 3 (UI polish) remain — see PLAN-phrase-rhymes.md.
- [x] Optional "strict" mode that hides homophones (different spelling, same sound). *(2026-06-11)*
- [ ] Eye-rhyme toggle (love/move, cat/coat) surfaced as its own bucket.
- [x] Per-result "why" tooltip (show the shared phonemes). *(2026-06-11)*
- [x] Tolerate punctuation, accents and curly quotes in what you type. *(2026-08-01)*
- [x] A "did you mean" worth the name — edit distance, common words first. *(2026-08-01)*

## Nice-to-haves (web app)
- [ ] Favourites / a scratch pad to collect words while writing.
- [x] "Add my own word + pronunciation" for slang the dictionary lacks. *(2026-08-01)*
- [x] Light/dark theme toggle. *(2026-06-11)*
- [x] Shareable URL state (?word=songwriter). *(2026-06-11, plus &syl= and &strict=)*
- [ ] Let taught words sync via the URL or an export/import button (they're
      browser-local right now; `data/custom_words.txt` is the shareable half).

## Maybe
- [ ] Package the Python side for `pip install` with an entry-point console script.
- [ ] A proper pytest suite (selfcheck.py is the seed; parity.py is the other half).
- [ ] Syllable/meter helper for a whole line, not just one word.
