"""
engine.py
=========
The rhyme search itself.

Given a word — or, new in v0.3, a multi-word phrase — gather a candidate pool
from the reverse indices, then score every candidate against the target and
sort the matches into buckets:

    perfect     cat / hat,  songwriter / typewriter   (exact rhyme tail)
    slant       love / move,  writer / tiger          (near vowel or near coda)
    assonance   time / fire                            (same stressed vowel only)
    consonance  cat / coat                             (same final consonants)
    weak        running / morning                      (loose shared ending)

Phrases work by concatenating the per-word pronunciations ("buy a" ->
B AY1 AH0) and letting the usual last-stressed-vowel anchor find the tail.
Each match keeps a numeric score so results rank by closeness, plus a syllable
count for matching meter.  Within a bucket, common/singable words come first.
Standard library only.
"""

from itertools import islice

from .phonetics import (
    Rhyme, parse_pron, vowel_distance, cluster_similarity, strip_stress, is_vowel,
)
from .builder import load_custom_words
from .text import (
    rough_tokens, strip_edges, split_parts, has_compound, edit_distance,
)

CATEGORIES = ["perfect", "slant", "assonance", "consonance", "weak"]
CATEGORY_LABELS = {
    "perfect": "Perfect rhymes",
    "slant": "Slant / near rhymes",
    "assonance": "Assonance (same vowel)",
    "consonance": "Consonance (same ending sound)",
    "weak": "Loose / family endings",
}

# A phrase whose words have alternate pronunciations could explode into many
# combinations; cap the cartesian product.  8 keeps the common cases (one or
# two alternates somewhere in the phrase) without ever getting slow.
MAX_PHRASE_COMBOS = 8

# 'Did you mean' scoring.  A suggestion absent from the frequency list is
# penalised by more than one edit, so a common word one step further away still
# wins (love over uv for 'luv').  Same-first-letter guesses get a nudge.
RARE_PENALTY = 1.25
SAME_START_BONUS = 0.1


def _matched_syllables(a, b):
    """
    Count how many *syllables* (vowels) two pronunciations share at the end.
    Reward depth (songwriter / typewriter share two end-syllables) without
    rewarding a coincidentally shared onset consonant (cat / catt), which would
    float homophones above genuine rhymes.
    """
    vowels = 0
    for pa, pb in zip(reversed(a), reversed(b)):
        if strip_stress(pa) != strip_stress(pb):
            break
        if is_vowel(pa):
            vowels += 1
    return vowels


def score_pair(t, c):
    """
    Score one target Rhyme `t` against one candidate Rhyme `c`.
    Returns (category, score) or None if they don't rhyme usefully.
    """
    if not t.perfect_key or not c.perfect_key:
        return None

    # Perfect: identical rhyme tail. Deeper (multi-syllable) matches score more.
    if t.perfect_key == c.perfect_key:
        depth = _matched_syllables(t.phones, c.phones)   # shared end-syllables
        return ("perfect", 100.0 + depth)

    vd = vowel_distance(t.stressed_vowel, c.stressed_vowel)
    vowel_same = t.stressed_vowel == c.stressed_vowel
    scoda_same = t.stress_coda == c.stress_coda
    scoda_sim = cluster_similarity(t.stress_coda.split(), c.stress_coda.split())

    if vowel_same:
        # Same rhyme vowel; quality depends on the coda right after it.
        if scoda_same:
            return ("slant", 80.0)              # tails differ only deeper in
        if scoda_sim >= 0.5:
            return ("slant", 68.0 + 10.0 * scoda_sim)
        return ("assonance", 56.0)              # vowel echoes, coda unrelated

    # Different rhyme vowel.
    if scoda_same and t.stress_coda:
        if vd <= 2.0:
            return ("slant", 58.0 + (2.0 - vd) * 5.0)   # love / move
        return ("consonance", 50.0)             # cat / coat
    if vd <= 0.8 and scoda_sim >= 0.5:
        return ("slant", 52.0)                  # near vowel AND near coda
    if t.final_rime and t.final_rime == c.final_rime:
        return ("weak", 42.0)                   # loose shared ending (-ing, -er)
    if t.final_coda and t.final_coda == c.final_coda:
        return ("consonance", 46.0)             # share final consonants only
    return None


class Rhymer:
    """High-level rhyme search over a built Dictionary."""

    def __init__(self, dictionary):
        self.dict = dictionary

    # -- targets (word or phrase) ----------------------------------------------

    def _resolve_token(self, tok):
        """One typed word -> the dictionary word(s) it most likely means.

        Tried in order, most faithful first, so head-words that legitimately
        contain punctuation (``u.s.``, ``rock'n'roll``, ``eau-claire``) win
        before we start pulling them apart:

            as typed  ->  edges tidied  ->  compound glued  ->  compound split
        """
        if tok in self.dict:
            return [tok]
        bare = strip_edges(tok)
        if bare and bare in self.dict:
            return [bare]
        base = bare or tok
        if has_compound(base):
            parts = split_parts(base)
            if parts:
                glued = "".join(parts)
                if glued in self.dict:          # heart-break -> heartbreak
                    return [glued]
                return parts                    # else treat it as a phrase
        return [base] if base else []

    def _tokens(self, text):
        """Normalise typed text into dictionary words.

        Punctuation, accents and typographic quotes are cleaned off first, so
        ``"Café, don’t stop!"`` becomes ``[cafe, don't, stop]``.
        """
        out = []
        for raw in rough_tokens(text):
            out.extend(self._resolve_token(raw))
        return out

    def _phrase_prons(self, tokens):
        """Concatenated pronunciations for a phrase, capped cartesian product.
        Returns [] if any word is unknown."""
        combos = [[]]
        for w in tokens:
            prons = self.dict.pronunciations(w)
            if not prons:
                return []
            combos = list(islice(
                (base + list(p) for base in combos for p in prons),
                MAX_PHRASE_COMBOS,
            ))
        return combos

    def _target_rhymes(self, text):
        tokens = self._tokens(text)
        if not tokens:
            return []
        if len(tokens) == 1:
            return self.dict.rhymes_of(tokens[0])
        return [Rhyme(c) for c in self._phrase_prons(tokens)]

    # -- search -----------------------------------------------------------------

    def search(self, word, per_category=200, min_score=0.0, strict=False):
        """Find rhymes for `word` (a single word or a spaced phrase).
        Returns {category: [ {word,score,syllables,rank}... ]}.

        strict=True hides homophones: candidates with a pronunciation identical
        to the query's (ignoring stress digits), e.g. ate/eight.
        """
        tokens = self._tokens(word)
        target_rhymes = self._target_rhymes(word)
        if not target_rhymes:
            return {cat: [] for cat in CATEGORIES}

        candidates = self._candidate_words(target_rhymes)
        # Never offer the query back — for a phrase, none of its own words
        # ("buy a car" shouldn't proudly suggest "car").
        for t in tokens:
            candidates.discard(t)

        target_keys = {tuple(strip_stress(p) for p in r.phones) for r in target_rhymes}

        best = {}
        for cw in candidates:
            if strict and any(
                tuple(strip_stress(p) for p in c.phones) in target_keys
                for c in self.dict.rhymes_of(cw)
            ):
                continue
            top = None
            for t in target_rhymes:
                for c in self.dict.rhymes_of(cw):
                    res = score_pair(t, c)
                    if res is None:
                        continue
                    cat, sc = res
                    if top is None or sc > top[1]:
                        top = (cat, sc, c.syllables)
            if top is not None and top[1] >= min_score:
                best[cw] = top

        target_syll = min(r.syllables for r in target_rhymes)
        grouped = {cat: [] for cat in CATEGORIES}
        for w, (cat, sc, syll) in best.items():
            grouped[cat].append({
                "word": w, "score": round(sc, 2),
                "syllables": syll, "rank": self.dict.rank(w),
            })
        for cat in CATEGORIES:
            # Closest first (score), then most common, then nearest meter, then a-z.
            grouped[cat].sort(key=lambda it: (
                -it["score"], it["rank"], abs(it["syllables"] - target_syll), it["word"]
            ))
            grouped[cat] = grouped[cat][:per_category]
        return grouped

    def _candidate_words(self, target_rhymes):
        d = self.dict
        cand = set()
        for tr in target_rhymes:
            cand |= d.index_perfect.get(tr.perfect_key, set())
            cand |= d.index_vowel.get(tr.stressed_vowel, set())
            cand |= d.index_coda.get(tr.final_coda, set())
            cand |= d.index_rime.get(tr.final_rime, set())
        return cand

    # -- teaching it new words -------------------------------------------------

    def phones_for_recipe(self, recipe):
        """Turn a 'sounds like' recipe into phonemes, or None if it can't.

        ``"vibe -ing"``   -> ``[V, AY1, B, IH0, NG]``   (the ``-`` piece loses
        its stress, so the beat stays on *vibe*)
        ``"/Y IY1 T/"``   -> ``[Y, IY1, T]``            (raw ARPABET, escape hatch)
        """
        recipe = recipe.strip()
        if len(recipe) > 1 and recipe.startswith("/") and recipe.endswith("/"):
            phones = recipe[1:-1].upper().split()
            return phones or None
        phones = []
        for piece in recipe.split():
            quiet = piece.startswith("-")
            piece = piece.lstrip("-")
            resolved = self._resolve_token(piece.lower())
            if not resolved:
                return None
            for tok in resolved:
                prons = self.dict.pronunciations(tok)
                if not prons:
                    return None
                part = list(prons[0])
                if quiet:
                    part = [strip_stress(p) + "0" if is_vowel(p) else p for p in part]
                phones.extend(part)
        return phones or None

    def teach(self, word, recipe):
        """Teach one new word.  Returns True if the dictionary grew."""
        tokens = self._tokens(word)
        if len(tokens) != 1:
            return False
        phones = self.phones_for_recipe(recipe)
        if not phones:
            return False
        return self.dict.add_word(tokens[0], phones)

    def teach_from_file(self, path=None):
        """Apply data/custom_words.txt if it exists.  Returns (added, failed)."""
        entries = load_custom_words(path) if path else load_custom_words()
        added, failed = [], []
        for word, recipe in entries:
            (added if self.teach(word, recipe) else failed).append(word)
        return added, failed

    # -- helpers --------------------------------------------------------------

    def known(self, text):
        """True if the word — or every word of the phrase — is in the dictionary."""
        tokens = self._tokens(text)
        return bool(tokens) and all(t in self.dict for t in tokens)

    def unknown_tokens(self, text):
        """The words of `text` the dictionary doesn't know (order preserved)."""
        return [t for t in self._tokens(text) if t not in self.dict]

    def pronunciation_str(self, text):
        tokens = self._tokens(text)
        if not tokens:
            return []
        if len(tokens) == 1:
            return [" ".join(p) for p in self.dict.pronunciations(tokens[0])]
        return [" ".join(c) for c in self._phrase_prons(tokens)]

    def suggest(self, word, limit=8):
        """'Did you mean' for an unknown word: nearest spellings, common first.

        Bounded edit distance over a cheap pre-filtered pool (similar length,
        sharing a first or last letter), then scored.  Distance dominates, but a
        word missing from the frequency list pays more than a whole edit — so
        ``luv`` offers *love*, not the technically-closer *uv* and *lu*.
        """
        word = strip_edges(word.lower())
        if not word:
            return []
        maxd = 2 if len(word) <= 7 else 3
        first = word[0]
        # Only short queries get the (expensive) wrong-first-letter net cast.
        last = word[-1] if len(word) <= 6 else None
        hits = []
        min_len = 3 if len(word) >= 3 else 1
        for w in self.dict.spelling_neighbours(first, last):
            if w == word or len(w) < min_len:
                continue          # 'l', 'uv' and friends are never what you meant
            if abs(len(w) - len(word)) > maxd:
                continue
            d = edit_distance(word, w, maxd)
            if d > maxd:
                continue
            rank = self.dict.rank(w)
            score = d + (RARE_PENALTY if rank >= 10 ** 9 else 0.0)
            if w[0] != first:
                score += SAME_START_BONUS
            hits.append((score, rank, abs(len(w) - len(word)), w))
        hits.sort()
        return [h[3] for h in hits[:limit]]
