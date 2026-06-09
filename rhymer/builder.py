"""
builder.py
==========
Builds the dual dictionary from the CMU Pronouncing Dictionary.

"Dual" because we keep it pointing both ways:
  * forward:  word  -> list of pronunciations      (look up how a word sounds)
  * backward: rhyme key -> set of words            (find words that sound alike)

A small word-frequency list is also loaded so that common, singable words rank
ahead of obscure ones in the results.  If the raw data files are missing they
are downloaded once from public sources, then cached on disk.  Stdlib only.
"""

import os
import urllib.request

from .phonetics import Rhyme, parse_pron

CMUDICT_URL = "https://raw.githubusercontent.com/cmusphinx/cmudict/master/cmudict.dict"
FREQ_URL = "https://raw.githubusercontent.com/first20hours/google-10000-english/master/google-10000-english.txt"

_DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
DEFAULT_DICT_PATH = os.path.join(_DATA_DIR, "cmudict.dict")
DEFAULT_FREQ_PATH = os.path.join(_DATA_DIR, "word_frequency.txt")


def _ensure_file(path, url, label):
    if os.path.exists(path):
        return path
    os.makedirs(os.path.dirname(path), exist_ok=True)
    print(f"Downloading {label} (one time)...")
    urllib.request.urlretrieve(url, path)
    print("Saved to", path)
    return path


def ensure_dict_file(path=DEFAULT_DICT_PATH):
    return _ensure_file(path, CMUDICT_URL, "the CMU Pronouncing Dictionary")


def load_frequency(path=DEFAULT_FREQ_PATH):
    """Return {word: rank} with rank 0 = most common. Missing file -> {}."""
    try:
        _ensure_file(path, FREQ_URL, "the word-frequency list")
    except Exception:
        return {}
    rank = {}
    with open(path, encoding="utf-8") as fh:
        for i, line in enumerate(fh):
            w = line.strip().lower()
            if w and w not in rank:
                rank[w] = i
    return rank


def _clean_word(raw):
    """cmudict marks alternates like read(2); strip that tag, keep the word."""
    if "(" in raw:
        raw = raw[: raw.index("(")]
    return raw


def load_pronunciations(path=DEFAULT_DICT_PATH):
    """Parse the raw dictionary into {word: [pron, ...]} (phones as lists)."""
    ensure_dict_file(path)
    words = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith(";;;"):
                continue
            if "#" in line:
                line = line[: line.index("#")].strip()
            parts = line.split()
            if len(parts) < 2:
                continue
            word = _clean_word(parts[0]).lower()
            words.setdefault(word, []).append(parts[1:])
    return words


class Dictionary:
    """
    The built dual dictionary plus reverse rhyme indices.

    Reverse indices map a rhyme key to the words sharing it, so a query gathers
    a candidate pool instantly instead of scanning all 135k words:
        perfect : exact rhyme tail   (perfect rhymes)
        vowel   : stressed vowel      (assonance)
        coda    : final consonants    (consonance)
        rime    : final vowel+coda    (loose endings like -ing, -tion)
    """

    def __init__(self, pronunciations, freq_rank=None):
        self.pron = pronunciations                  # word -> [ [phones], ... ]
        self.freq_rank = freq_rank or {}            # word -> commonness rank
        self.rhyme = {}                             # word -> [Rhyme, ...]
        self.index_perfect = {}
        self.index_vowel = {}
        self.index_coda = {}
        self.index_rime = {}
        self._build_indices()

    @classmethod
    def load(cls, dict_path=DEFAULT_DICT_PATH, freq_path=DEFAULT_FREQ_PATH):
        return cls(load_pronunciations(dict_path), load_frequency(freq_path))

    def _add(self, index, key, word):
        if not key:
            return
        index.setdefault(key, set()).add(word)

    def _build_indices(self):
        for word, prons in self.pron.items():
            rhymes = []
            for phones in prons:
                r = Rhyme(parse_pron(phones))
                rhymes.append(r)
                self._add(self.index_perfect, r.perfect_key, word)
                self._add(self.index_vowel, r.stressed_vowel, word)
                self._add(self.index_coda, r.final_coda, word)
                self._add(self.index_rime, r.final_rime, word)
            self.rhyme[word] = rhymes

    # -- convenience lookups --------------------------------------------------

    def __contains__(self, word):
        return word.lower() in self.pron

    def __len__(self):
        return len(self.pron)

    def pronunciations(self, word):
        return self.pron.get(word.lower(), [])

    def rhymes_of(self, word):
        return self.rhyme.get(word.lower(), [])

    def rank(self, word):
        """Commonness rank (lower = more common); big number if unknown."""
        return self.freq_rank.get(word.lower(), 10 ** 9)
