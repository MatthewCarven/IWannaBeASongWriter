"""
phonetics.py
============
ARPABET phonetics helpers for the rhyme engine.

The CMU Pronouncing Dictionary describes each word with ARPABET phonemes.
Vowels carry a stress digit:  0 = unstressed, 1 = primary, 2 = secondary.
Example:  songwriter -> S AO1 NG R AY2 T ER0

This module knows how to:
  * tell vowels from consonants and read stress,
  * split a pronunciation into the pieces that matter for rhyming
    (the rhyme tail, the stressed vowel, the coda right after it...),
  * measure how *near* two vowels or two consonants sound, which is what
    turns a strict rhyme finder into a slant-rhyme finder.

Pure standard library, no dependencies.
"""

# --- The ARPABET phoneme inventory -----------------------------------------

VOWELS = {
    "AA", "AE", "AH", "AO", "AW", "AY", "EH", "ER",
    "EY", "IH", "IY", "OW", "OY", "UH", "UW",
}

CONSONANTS = {
    "B", "CH", "D", "DH", "F", "G", "HH", "JH", "K", "L", "M", "N",
    "NG", "P", "R", "S", "SH", "T", "TH", "V", "W", "Y", "Z", "ZH",
}

# --- Vowel "sound space" ----------------------------------------------------
# Approximate articulatory coordinates (front<->back, high<->low, rounding).
# Distances let us say "AH and AO are close, IY and AA are far".  Rough, but
# they rank slant rhymes well.
#                  front(0..2)  height(0..2)  round(0/1)
VOWEL_SPACE = {
    "IY": (0.0, 0.0, 0),   # beat
    "IH": (0.0, 0.3, 0),   # bit
    "EY": (0.0, 0.7, 0),   # bait
    "EH": (0.0, 1.0, 0),   # bed
    "AE": (0.0, 2.0, 0),   # cat
    "AA": (2.0, 2.0, 0),   # father
    "AO": (2.0, 1.5, 1),   # thought
    "AH": (1.0, 1.0, 0),   # cut / schwa
    "ER": (1.0, 1.0, 0),   # bird
    "UH": (2.0, 0.3, 1),   # book
    "UW": (2.0, 0.0, 1),   # boot
    "OW": (2.0, 0.8, 1),   # boat
    "AW": (1.0, 1.5, 0.5), # cow
    "AY": (1.0, 1.5, 0),   # hide
    "OY": (1.5, 1.0, 0.5), # boy
}

# --- Consonant features -----------------------------------------------------
# (place, manner, voiced)  to judge how related two consonants sound, e.g. the
# coda match in love / move, or the family feel of M / N / NG.
CONS_FEATURES = {
    "P":  ("bilabial",    "stop",      False),
    "B":  ("bilabial",    "stop",      True),
    "T":  ("alveolar",    "stop",      False),
    "D":  ("alveolar",    "stop",      True),
    "K":  ("velar",       "stop",      False),
    "G":  ("velar",       "stop",      True),
    "CH": ("postalv",     "affricate", False),
    "JH": ("postalv",     "affricate", True),
    "F":  ("labiodental", "fricative", False),
    "V":  ("labiodental", "fricative", True),
    "TH": ("dental",      "fricative", False),
    "DH": ("dental",      "fricative", True),
    "S":  ("alveolar",    "fricative", False),
    "Z":  ("alveolar",    "fricative", True),
    "SH": ("postalv",     "fricative", False),
    "ZH": ("postalv",     "fricative", True),
    "HH": ("glottal",     "fricative", False),
    "M":  ("bilabial",    "nasal",     True),
    "N":  ("alveolar",    "nasal",     True),
    "NG": ("velar",       "nasal",     True),
    "L":  ("alveolar",    "liquid",    True),
    "R":  ("postalv",     "liquid",    True),
    "W":  ("bilabial",    "glide",     True),
    "Y":  ("palatal",     "glide",     True),
}


# --- Basic phoneme helpers --------------------------------------------------

def strip_stress(phone):
    """'AO1' -> 'AO', 'NG' -> 'NG'."""
    if phone and phone[-1].isdigit():
        return phone[:-1]
    return phone


def is_vowel(phone):
    return strip_stress(phone) in VOWELS


def stress_of(phone):
    """Return 0/1/2 for a vowel, or None for a consonant."""
    if phone and phone[-1].isdigit():
        return int(phone[-1])
    return None


def syllable_count(phones):
    """Number of syllables = number of vowel phonemes."""
    return sum(1 for p in phones if is_vowel(p))


# --- Nearness measures ------------------------------------------------------

def vowel_distance(a, b):
    """Euclidean distance in the rough vowel space (0 = identical)."""
    a, b = strip_stress(a), strip_stress(b)
    if a == b:
        return 0.0
    pa, pb = VOWEL_SPACE.get(a), VOWEL_SPACE.get(b)
    if pa is None or pb is None:
        return 9.0
    return sum((x - y) ** 2 for x, y in zip(pa, pb)) ** 0.5


def consonant_similarity(a, b):
    """1.0 = identical, down to ~0 = unrelated. Used for slant coda matching."""
    a, b = strip_stress(a), strip_stress(b)
    if a == b:
        return 1.0
    fa, fb = CONS_FEATURES.get(a), CONS_FEATURES.get(b)
    if fa is None or fb is None:
        return 0.0
    place_a, manner_a, voice_a = fa
    place_b, manner_b, voice_b = fb
    score = 0.0
    if manner_a == manner_b:
        score += 0.5
    if place_a == place_b:
        score += 0.3
    if voice_a == voice_b:
        score += 0.2
    return score


def cluster_similarity(c1, c2):
    """Compare two consonant clusters (lists of phones), aligned from the end."""
    if c1 == c2:
        return 1.0
    if not c1 and not c2:
        return 1.0
    if not c1 or not c2:
        return 0.0
    pairs = list(zip(reversed(c1), reversed(c2)))
    return sum(consonant_similarity(a, b) for a, b in pairs) / max(len(c1), len(c2))


# --- Rhyme decomposition ----------------------------------------------------

class Rhyme:
    """The rhyme-relevant breakdown of a single pronunciation."""

    __slots__ = (
        "phones", "syllables",
        "perfect_key",     # stressed vowel -> end, stress stripped (perfect rhyme)
        "stressed_vowel",  # the last stressed vowel                 (assonance)
        "stress_coda",     # consonants right after the stressed vowel (slant)
        "final_coda",      # trailing consonants of the whole word    (consonance)
        "final_rime",      # last vowel + trailing consonants         (loose ending)
        "tail_phones",     # stripped phones from last stressed vowel (depth)
    )

    def __init__(self, phones):
        self.phones = phones
        self.syllables = syllable_count(phones)

        vowel_idx = [i for i, p in enumerate(phones) if is_vowel(p)]
        if not vowel_idx:
            self.perfect_key = ""
            self.stressed_vowel = ""
            self.stress_coda = ""
            self.final_coda = ""
            self.final_rime = ""
            self.tail_phones = []
            return

        # Anchor on the LAST stressed vowel by position (primary OR secondary).
        # Rhymes hang off the end of a word: songwriter (S AO1 NG R AY2 T ER0)
        # rhymes on AY2 T ER0 (-writer), not the earlier primary AO1.
        lsi = None
        for i in vowel_idx:
            if stress_of(phones[i]) in (1, 2):
                lsi = i
        if lsi is None:
            lsi = vowel_idx[-1]

        tail = [strip_stress(p) for p in phones[lsi:]]
        self.tail_phones = tail
        self.perfect_key = " ".join(tail)
        self.stressed_vowel = strip_stress(phones[lsi])

        # Coda of the stressed syllable: consonants right after the rhyme vowel,
        # up to the next vowel.  This is what makes cat/cab a slant rhyme.
        j = lsi + 1
        scoda = []
        while j < len(phones) and not is_vowel(phones[j]):
            scoda.append(strip_stress(phones[j]))
            j += 1
        self.stress_coda = " ".join(scoda)

        # Final syllable, for consonance / loose-ending matching.
        lvi = vowel_idx[-1]
        self.final_coda = " ".join(strip_stress(p) for p in phones[lvi + 1:])
        self.final_rime = " ".join(strip_stress(p) for p in phones[lvi:])


def parse_pron(pron):
    """'S AO1 NG' (str) or already-split list -> list of phones."""
    if isinstance(pron, str):
        return pron.split()
    return list(pron)
