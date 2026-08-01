#!/usr/bin/env python3
"""
parity.py — prove the browser engine and the Python engine still agree.

The rhyme engine exists twice: once in ``rhymer/`` (Python, the CLI) and once
mirrored in JavaScript inside ``build_app.py`` (what ships in index.html).  Two
copies of the same logic is the main way this project can quietly break, so this
runs both over the same queries and diffs the answers.

    python parity.py            # needs node on PATH and a built index.html

Checks, for every query: the tokens it resolves to, all five rhyme buckets
(normal and strict), and the 'did you mean' list for mis-spellings.
Exits non-zero on the first disagreement it finds.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

from rhymer.builder import Dictionary
from rhymer.engine import Rhymer, CATEGORIES

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.join(HERE, "index.html")
TOP = 50            # compare this many results per bucket

QUERIES = [
    "songwriter", "love", "fire", "orange", "music", "night", "heart", "blue",
    "ate", "cat", "guitar", "tomorrow",
    # phrases
    "buy a car", "see the light", "buy a",
    # typed the way people actually type
    "fire,", "Fire", "  love  ", "café", "heart-break", "rock/roll",
    "u.s.", "rock'n'roll", "don’t", "“fire”…", "buy a car!",
    # baked-in custom words (data/custom_words.txt)
    "vibing", "tiktok", "hoodie", "yeet", "twerk", "emoji",
]

MISSPELLINGS = [
    "luv", "sonwriter", "hart", "musik", "phire", "gitar", "freedum",
    "beleive", "lonelyness", "zzzxqq",
]

DRIVER = r"""
(async () => {
  const dictText = await gunzipB64(DICT_B64);
  const freqText = await gunzipB64(FREQ_B64);
  const fw = freqText.split("\n");
  for (let i = 0; i < fw.length; i++) RANK.set(fw[i], i);
  DICT_TEXT = dictText;
  buildIndices();

  const IN = JSON.parse(process.argv[2]);
  const out = { tokens: {}, results: {}, strict: {}, suggest: {} };
  for (const q of IN.queries) {
    out.tokens[q] = tokenize(q);
    const res = search(q);
    const norm = {}, strict = {};
    for (const cat of CATS) {
      const items = res ? res.groups[cat] : [];
      norm[cat] = items.slice(0, IN.top).map(it => it.word);
      strict[cat] = items.filter(it => !it.homo).slice(0, IN.top).map(it => it.word);
    }
    out.results[q] = norm;
    out.strict[q] = strict;
  }
  for (const w of IN.misspellings) out.suggest[w] = suggest(w, 6);
  process.stdout.write(JSON.stringify(out));
})();
"""


def js_engine_source():
    """The engine half of the shipped script — everything above the UI code."""
    if not os.path.exists(APP):
        sys.exit("index.html not found — run `python build_app.py` first.")
    with open(APP, encoding="utf-8") as fh:
        html = fh.read()
    script = re.search(r"<script>(.*)</script>", html, re.S)
    if not script:
        sys.exit("no <script> block in index.html")
    body = script.group(1)
    cut = body.index("// ---- UI ---")
    return body[:cut]


def run_js(payload):
    node = shutil.which("node")
    if not node:
        sys.exit("node not found on PATH — install Node to run the parity check.")
    # Written to the OS temp dir, not the project folder: on a mounted drive
    # the scratch file often can't be deleted afterwards.
    tmp = tempfile.mkdtemp(prefix="rhyme-parity-")
    path = os.path.join(tmp, "engine.js")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(js_engine_source() + DRIVER)
    try:
        proc = subprocess.run([node, path, json.dumps(payload)],
                              capture_output=True, text=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if proc.returncode != 0:
        sys.exit("node failed:\n" + proc.stderr[-2000:])
    return json.loads(proc.stdout)


def main():
    rhymer = Rhymer(Dictionary.load())
    added, failed = rhymer.teach_from_file()
    if failed:
        sys.exit("data/custom_words.txt has unreadable entries: " + ", ".join(failed))
    print(f"Python engine ready ({len(rhymer.dict):,} words, "
          f"{len(added)} custom).  Running the browser engine under node...")

    js = run_js({"queries": QUERIES, "misspellings": MISSPELLINGS, "top": TOP})

    problems = []

    def compare(label, want, got):
        if want != got:
            problems.append(f"{label}\n     python: {want}\n     js:     {got}")

    for q in QUERIES:
        compare(f"tokens for {q!r}", rhymer._tokens(q), js["tokens"][q])
        for strict in (False, True):
            res = rhymer.search(q, strict=strict)
            side = js["strict" if strict else "results"][q]
            for cat in CATEGORIES:
                want = [it["word"] for it in res[cat]][:TOP]
                compare(f"{'strict ' if strict else ''}{cat} for {q!r}",
                        want, side[cat][:TOP])

    for w in MISSPELLINGS:
        compare(f"suggest({w!r})", rhymer.suggest(w, 6), js["suggest"][w])

    checked = len(QUERIES) * (1 + 2 * len(CATEGORIES)) + len(MISSPELLINGS)
    if problems:
        print(f"\nPARITY FAILED — {len(problems)} of {checked} comparisons differ:\n")
        for p in problems[:20]:
            print("  * " + p)
        if len(problems) > 20:
            print(f"  ... and {len(problems) - 20} more")
        return 1
    print(f"PARITY OK — {checked} comparisons across {len(QUERIES)} queries "
          f"agree exactly (tokens, 5 buckets x normal/strict, did-you-mean).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
