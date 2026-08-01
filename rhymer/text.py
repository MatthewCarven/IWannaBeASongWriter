"""
text.py
=======
Turning what a songwriter actually types into words the dictionary knows.

People paste lyrics.  They type ``fire,`` with the comma still attached, curly
apostrophes from a word processor, ``heart-break`` with a hyphen, ``cafe`` with
an accent.  None of that is in the CMU dictionary, whose head-words only ever
contain letters, ``'``, ``-`` and ``.``.

So we clean the text down to that alphabet, then let the engine decide how to
split what's left (it needs the dictionary to choose between ``heartbreak`` and
``heart break``).  Everything here is pure text work — no dictionary, no state.
"""

import re
import unicodedata

# Characters a CMU head-word may legitimately contain, plus the separators we
# might still want to split on later.  Anything else becomes a space.
_KEEP = set("abcdefghijklmnopqrstuvwxyz'.-/")

# Typographic characters a word processor inserts, mapped back to plain ASCII.
_LOOKALIKES = {
    "‘": "'", "’": "'", "‛": "'", "ʼ": "'", "´": "'",
    "“": '"', "”": '"',
    "‐": "-", "‑": "-", "‒": "-", "–": "-", "—": "-",
    "―": "-", "−": "-",
    " ": " ", "…": " ",
}

_SPLIT_ON = re.compile(r"[-/]")


def basic_clean(text):
    """Lower-case, de-accent, de-curl, and blank out anything else.

    ``"Café — don’t stop!"`` -> ``"cafe - don't stop "``
    """
    if not text:
        return ""
    text = "".join(_LOOKALIKES.get(ch, ch) for ch in text)
    # NFKD splits 'e' + combining acute; dropping the combining marks de-accents.
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.lower()
    return "".join(ch if ch in _KEEP or ch.isspace() else " " for ch in text)


def rough_tokens(text):
    """Whitespace-split a cleaned string into candidate words."""
    return [t for t in basic_clean(text).split() if t]


def strip_edges(token):
    """Drop leading/trailing punctuation, keep it inside.

    ``"fire."`` -> ``"fire"``,  ``"'til"`` -> ``"til"``,  but ``"rock'n'roll"``
    and ``"u.s."`` survive intact when tried *before* this is called.
    """
    return token.strip("'.-/")


def split_parts(token):
    """Split a hyphen/slash compound into its pieces (edges tidied)."""
    return [p for p in (strip_edges(p) for p in _SPLIT_ON.split(token)) if p]


def has_compound(token):
    return "-" in token or "/" in token


# Mis-spellings and song-writer spellings mangle vowels far more often than
# consonants (luv/love, gitar/guitar, tonite/tonight), so a vowel-for-vowel
# swap costs half of a real edit.
_VOWEL_LETTERS = set("aeiouy")


def substitution_cost(x, y):
    if x == y:
        return 0.0
    if x in _VOWEL_LETTERS and y in _VOWEL_LETTERS:
        return 0.5
    return 1.0


def edit_distance(a, b, maxd):
    """Levenshtein distance, abandoned early once it can only exceed ``maxd``.

    Returns ``maxd + 1`` rather than the true distance when it blows the budget,
    which is all the caller needs to reject a candidate.  Substitutions are
    weighted by :func:`substitution_cost`.
    """
    la, lb = len(a), len(b)
    if abs(la - lb) > maxd:
        return maxd + 1
    if a == b:
        return 0.0
    prev = [float(j) for j in range(lb + 1)]
    for i in range(1, la + 1):
        cur = [float(i)] + [0.0] * lb
        row_best = float(i)
        for j in range(1, lb + 1):
            v = min(prev[j] + 1.0,
                    cur[j - 1] + 1.0,
                    prev[j - 1] + substitution_cost(a[i - 1], b[j - 1]))
            cur[j] = v
            if v < row_best:
                row_best = v
        if row_best > maxd:
            return maxd + 1
        prev = cur
    return prev[lb]
