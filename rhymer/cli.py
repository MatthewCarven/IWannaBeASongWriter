"""
cli.py
======
Command-line rhyme finder.

    python -m rhymer.cli songwriter
    python -m rhymer.cli "buy a car"
    python -m rhymer.cli love --only perfect,slant --limit 15
    python -m rhymer.cli orange --syllables 2

(or use the convenience wrapper:  python rhyme.py songwriter)
"""

import argparse
import sys

from .builder import Dictionary
from .engine import Rhymer, CATEGORIES, CATEGORY_LABELS


def _format_group(label, items, limit):
    lines = [f"\n  {label}  ({len(items)})"]
    if not items:
        lines.append("      —")
        return "\n".join(lines)
    for it in items[:limit]:
        syl = it["syllables"]
        dots = "•" * syl
        lines.append(f"      {it['word']:<22} {dots:<8} {syl} syl")
    if len(items) > limit:
        lines.append(f"      ... and {len(items) - limit} more")
    return "\n".join(lines)


def run(argv=None):
    parser = argparse.ArgumentParser(
        prog="rhyme",
        description="Find rhymes for a word or phrase using the CMU Pronouncing Dictionary.",
    )
    parser.add_argument("word", help='the word (or quoted phrase, e.g. "buy a car") to rhyme')
    parser.add_argument("--limit", type=int, default=20,
                        help="max results shown per category (default 20)")
    parser.add_argument("--only", default="",
                        help="comma list of categories: perfect,slant,assonance,consonance,weak")
    parser.add_argument("--syllables", type=int, default=None,
                        help="only show results with this many syllables")
    parser.add_argument("--strict", action="store_true",
                        help="hide homophones (same sound, different spelling)")
    args = parser.parse_args(argv)

    rhymer = Rhymer(Dictionary.load())
    _added, failed = rhymer.teach_from_file()
    if failed:
        print("(couldn't read these from data/custom_words.txt: "
              + ", ".join(failed) + ")", file=sys.stderr)

    if not rhymer.known(args.word):
        missing = rhymer.unknown_tokens(args.word)
        if len(args.word.split()) > 1 and missing:
            print(f'"{args.word}": the dictionary doesn\'t know '
                  + ", ".join(f'"{m}"' for m in missing) + ".")
        else:
            print(f'"{args.word}" is not in the dictionary.')
        suggestions = rhymer.suggest(missing[0] if missing else args.word)
        if suggestions:
            print("Did you mean:", ", ".join(suggestions))
        print("Or teach it: add a line to data/custom_words.txt, "
              'e.g. "vibing = vibe -ing".')
        return 1

    prons = rhymer.pronunciation_str(args.word)
    print(f'\n{args.word}   [{"  |  ".join(prons)}]')

    only = {c.strip() for c in args.only.split(",") if c.strip()}
    results = rhymer.search(args.word, strict=args.strict)

    for cat in CATEGORIES:
        if only and cat not in only:
            continue
        items = results[cat]
        if args.syllables is not None:
            items = [it for it in items if it["syllables"] == args.syllables]
        print(_format_group(CATEGORY_LABELS[cat], items, args.limit))
    print()
    return 0


if __name__ == "__main__":
    sys.exit(run())
