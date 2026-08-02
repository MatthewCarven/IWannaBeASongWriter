# TODO / ideas

## Where we're up to (updated 2026-08-02)
v0.4.0 **pushed** (a76a828) — origin/main up to date, Pages site serving it
(footer build date 2026-08-01, teach panel live). Punctuation-tolerant queries,
real "did you mean", teach-it-a-word. selfcheck 41/41, parity 362/362,
headless UI test green. Field test below, then pick the next feature.

## Field test (Matthew) — v0.4.0, still open
Open the live site (or `index.html` locally) and try these. Each line says what
a **pass** looks like, so you can tick them off without needing me.

- [x] `git push` — done *(2026-08-02)*. Hard-refresh the Pages site first
      (Ctrl+F5); the 1.28 MB HTML caches eagerly and you'll see the old one otherwise.
      *Pass: the footer reads 2026-08-01 or later.*
- [ ] **Punctuation.** Search `fire,` then `Café` then `heart-break` then `“fire”`.
      *Pass: all four find the word. The search box rewrites itself to what it
      actually looked up — `cafe`, `heartbreak`.*
- [ ] **Did you mean.** Search `luv`, then `gitar`, then `sonwriter`.
      *Pass: a "Did you mean …?" line appears with real words in it (love,
      guitar, songwriter), and clicking one runs that search.*
- [ ] **Teach it a word — the stress trick.** Search something it lacks (`rizz`,
      `sus`, `vibin`). In the teach box type a spelling made of words it knows.
      Try both `vibe ing` and `vibe -ing` and watch the preview line change:
      *Pass: `vibe ing` previews `V AY1 B IH1 NG` and offers* thing, everything*;
      `vibe -ing` previews `V AY1 B IH0 NG` and offers* describing, bribing*.
      The `-` marks a piece that isn't a beat.* Then hit Add.
- [ ] **Taught words stick.** After adding one: search a word that rhymes with it.
      *Pass: your word appears in the results with a ★. Reload the page —
      the "Words you taught it" chip is still there and the word still works.
      Click the × on the chip and it's forgotten.*
- [ ] **Raw phonemes escape hatch.** Teach one with e.g. `/R IH1 Z/`.
      *Pass: preview shows `R IH1 Z` and rhymes with* is, his, does.
- [ ] Still outstanding from **v0.2.0** (never field-tested): hover a result for
      the why-tooltip; flip ☀/☾ and reload (choice should stick); open a URL like
      `?word=songwriter&strict=1` in a fresh tab.

Anything that misbehaves: note the exact input and what you got. `python parity.py`
and `python selfcheck.py` both pass on your machine, so a UI-only bug is the
likely shape of anything you find.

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
- [x] Stale `.git/index.lock` cleared; dead locks now parked in `.git/stale-locks/`
      (invisible to git, no project-root clutter). *(2026-08-02)*
- [x] Push the v0.4.0 commit. *(2026-08-02)*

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
