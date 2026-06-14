# IWannaBeASongWriter — Rhyme Studio

A rhyme finder for songwriters, built on the **CMU Pronouncing Dictionary**.
It downloads the phonetic dictionary, builds a *dual dictionary* (words ↔ their
phonetic spellings), and uses the sounds — not the spelling — to find words that
rhyme. It finds **perfect rhymes, slant rhymes, assonance, consonance and loose
family endings**, ranked by how close they sound, with syllable counts so you can
match your meter.

There are two ways to use it: a click-and-type **web app**, and a **command-line
tool / Python module**.

---

## 1. The web app (no setup)

Open **`index.html`** in any modern browser (double-click it).

- Type a word, hit **Rhyme**.
- Results are grouped: Perfect → Slant → Assonance → Consonance → Loose.
- Filter by syllable count, and click any rhyme to jump to *its* rhymes.
- Fully **offline** — the whole dictionary (126k words) is baked into the file.

That single HTML file is self-contained; you can email it, drop it on a USB stick,
or keep it in a bookmark. Nothing is sent anywhere.

In the app: hover any result for *why* it rhymes (the shared phonemes), use the
**Hide homophones** chip to drop same-sound words, flip light/dark with the ☀/☾
button, and share a search with a URL like `?word=songwriter&strict=1`.

You can also rhyme a whole **phrase** — type `buy a car` and you'll get
`guitar`; try `see the light` → `satellite`. The phrase's pronunciations are
joined together and the rhyme hangs off the ending, just like a sung line.

## 2. The command line

No installation, no dependencies — just Python 3.8+.

```bash
python rhyme.py songwriter
python rhyme.py "buy a car"
python rhyme.py love --only perfect,slant --limit 15
python rhyme.py orange --syllables 2
```

Options:

| Flag | Meaning |
|------|---------|
| `--limit N` | max results shown per category (default 20) |
| `--only a,b` | only these categories: `perfect,slant,assonance,consonance,weak` |
| `--syllables N` | only show results with N syllables |
| `--strict` | hide homophones (same sound, different spelling: ate / eight) |

The first run downloads `cmudict.dict` and a word-frequency list into `data/`
(if they aren't already there), then works offline forever after.

## 3. As a Python module

```python
from rhymer import Rhymer, Dictionary

rhymer = Rhymer(Dictionary.load())
results = rhymer.search("songwriter")
for item in results["perfect"][:10]:
    print(item["word"], item["syllables"])
```

---

## How it works

1. **Download** the CMU Pronouncing Dictionary — ~135k words, each written in
   ARPABET phonemes with stress marks, e.g. `songwriter → S AO1 NG R AY2 T ER0`.
2. **Dual dictionary** — keep it pointing both ways: `word → pronunciation`, and
   `rhyme key → words`. The reverse keys are what make rhyme lookup instant.
3. **Decompose** each pronunciation around its **last stressed vowel** (rhymes
   hang off the *end* of a word — `songwriter` rhymes on `-writer`, not `song-`).
4. **Score** every candidate by how its sound compares, using rough vowel-space
   distances and consonant families so near-misses (slant rhymes) are found and
   ranked, not just exact matches.

### The five buckets

| Category | Means | Example vs *love* |
|----------|-------|-------------------|
| **Perfect** | identical from the stressed vowel on | glove, above, dove |
| **Slant** | near vowel or near ending | cover, mother, summer |
| **Assonance** | same stressed vowel, different ending | blood, young |
| **Consonance** | same closing consonants, different vowel | live, leave |
| **Loose** | a distant shared ending | (weakest echoes) |

Within each bucket, common/singable words are ranked first (using the frequency
list), and ties break toward your word's syllable count.

---

## Project layout

```
IWannaBeASongWriter/
├─ index.html        ← the self-contained web app (just open it)
├─ rhyme.py              ← CLI entry point:  python rhyme.py <word>
├─ build_app.py          ← rebuilds index.html from the data
├─ selfcheck.py          ← quick sanity tests:  python selfcheck.py
├─ rhymer/               ← the Python package
│  ├─ phonetics.py       ← ARPABET helpers, vowel/consonant nearness
│  ├─ builder.py         ← parse cmudict → dual dictionary + indices
│  ├─ engine.py          ← candidate gathering + rhyme scoring
│  └─ cli.py             ← command-line interface
└─ data/
   ├─ cmudict.dict       ← the CMU Pronouncing Dictionary (source)
   └─ word_frequency.txt ← commonness ranking for nicer ordering
```

## Rebuilding

If you change the engine and want the web app to match:

```bash
python build_app.py     # regenerates index.html
python selfcheck.py     # confirm nothing regressed
```

The web app and the Python engine share the exact same scoring logic, verified
to produce identical results.

## Credits

- **CMU Pronouncing Dictionary** (cmusphinx) — the phonetic data.
- **google-10000-english** (first20hours) — the word-frequency ordering.

No external Python packages required; standard library only.

---

## Host it on GitHub Pages (free, and the JS runs)

The repo *file viewer* shows HTML as text (that's the "GitHub won't run my JS"
you may have heard about). **GitHub Pages** is different — it serves the repo as
a live website where custom JavaScript runs normally. This app is a perfect fit:
one static file, no server, no external calls.

1. Push this folder to a repo (you run these):

   ```bash
   git init
   git add .
   git commit -m "Rhyme Studio v0.1.0"
   git branch -M main
   git remote add origin https://github.com/<you>/IWannaBeASongWriter.git
   git push -u origin main
   ```

2. On GitHub: **Settings → Pages → Source: Deploy from a branch → `main` / `(root)`**, Save.

3. Wait ~1 minute. It's live at `https://<you>.github.io/IWannaBeASongWriter/`,
   which loads `index.html` automatically.

Notes:
- `.nojekyll` is included so Pages serves the files as-is.
- The dictionary is baked into `index.html` (~1.3 MB, loads once) — no backend,
  nothing phones home, works the same as opening it locally.
- `rhyme_app.html` is kept as a tiny redirect to `index.html` so any old link
  still works.
