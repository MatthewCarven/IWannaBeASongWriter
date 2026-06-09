#!/usr/bin/env python3
"""
rhyme.py — convenience entry point.

    python rhyme.py songwriter
    python rhyme.py love --only perfect,slant

Same as `python -m rhymer.cli`.
"""

import sys

from rhymer.cli import run

if __name__ == "__main__":
    sys.exit(run())
