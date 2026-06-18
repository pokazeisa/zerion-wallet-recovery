"""Offline BIP39 format validation and batch scanning of wallet backups.

Everything in this module is deterministic and stdlib-only: no network access,
no randomness, and no embedded wordlists. A wordlist is supplied by the caller
as a file path so the toolkit stays small and auditable.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, List, Optional, Sequence

VALID_WORD_COUNTS = (12, 15, 18, 21, 24)
MNEMONIC_SPLIT = re.compile(r"[\s,]+")


class WordlistError(ValueError):
    """Raised when a supplied BIP39 wordlist file cannot be used."""


class Bip39Validator:
    """Validate BIP39 mnemonic *format* (word count, wordlist, checksum)."""

    def __init__(self, words: Sequence[str]) -> None:
