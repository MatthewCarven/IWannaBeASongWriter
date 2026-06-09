"""
rhymer — a phonetic rhyme finder built on the CMU Pronouncing Dictionary.

Quick start:
    from rhymer import Rhymer, Dictionary
    rhymer = Rhymer(Dictionary.load())
    results = rhymer.search("songwriter")
"""

from .builder import Dictionary, load_pronunciations
from .engine import Rhymer, CATEGORIES, CATEGORY_LABELS
from .phonetics import Rhyme

__all__ = [
    "Dictionary",
    "load_pronunciations",
    "Rhymer",
    "Rhyme",
    "CATEGORIES",
    "CATEGORY_LABELS",
]

__version__ = "0.1.0"
