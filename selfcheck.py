#!/usr/bin/env python3
"""
selfcheck.py — quick sanity checks on the rhyme engine.

    python selfcheck.py

Asserts a handful of known-good cases so you can confirm nothing regressed
after editing the engine.  Exits non-zero if any check fails.
"""

import sys
from rhymer.builder import Dictionary
from rhymer.engine import Rhymer

R = Rhymer(Dictionary.load())


def words(word, cat, n=400, **kw):
    return {it["word"] for it in R.search(word, **kw).get(cat, [])[:n]}


CHECKS = [
    # (description, condition)
    ("cat has perfect rhyme 'hat'",            "hat" in words("cat", "perfect")),
    ("cat has perfect rhyme 'flat'",           "flat" in words("cat", "perfect")),
    ("cat does NOT call 'dog' a perfect rhyme", "dog" not in words("cat", "perfect")),
    ("songwriter ~ typewriter (perfect)",      "typewriter" in words("songwriter", "perfect")),
    ("songwriter ~ writer (perfect)",          "writer" in words("songwriter", "perfect")),
    ("love ~ glove (perfect)",                 "glove" in words("love", "perfect")),
    ("love ~ above (perfect)",                 "above" in words("love", "perfect")),
    ("orange has no perfect rhyme",            len(R.search("orange")["perfect"]) == 0),
    ("orange ~ syringe (consonance)",          "syringe" in words("orange", "consonance")),
    ("fire ~ higher (perfect)",                "higher" in words("fire", "perfect")),
    ("blue ~ true (perfect)",                  "true" in words("blue", "perfect")),
    ("unknown word returns empty perfect",     R.search("zzzxqq")["perfect"] == []),
    ("dictionary loaded > 100k words",         len(R.dict) > 100_000),
    ("ate ~ eight (homophone kept by default)", "eight" in words("ate", "perfect")),
    ("strict mode hides eight for ate",        "eight" not in words("ate", "perfect", strict=True)),
    ("strict mode keeps real rhyme late",      "late" in words("ate", "perfect", strict=True)),
    # phrase queries (v0.3)
    ("'buy a car' ~ guitar (perfect)",         "guitar" in words("buy a car", "perfect")),
    ("'buy a car' does NOT suggest 'car'",     "car" not in words("buy a car", "perfect")),
    ("'buy a' ~ fire (slant)",                 "fire" in words("buy a", "slant")),
    ("'see the light' ~ satellite (perfect)",  "satellite" in words("see the light", "perfect")),
    ("phrase with unknown word -> empty",      R.search("buy a zzxqv")["perfect"] == []),
    ("known() understands phrases",            R.known("buy a car") and not R.known("buy a zzxqv")),
]


def main():
    ok = 0
    for desc, cond in CHECKS:
        mark = "PASS" if cond else "FAIL"
        print(f"[{mark}] {desc}")
        ok += bool(cond)
    print(f"\n{ok}/{len(CHECKS)} checks passed.")
    return 0 if ok == len(CHECKS) else 1


if __name__ == "__main__":
    sys.exit(main())
