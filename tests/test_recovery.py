"""Unit tests for offline mnemonic validation and backup scanning."""

import hashlib
import tempfile
import unittest
from pathlib import Path

from zerionwallet.recovery import BackupScanner, Bip39Validator

# Compact sample wordlist: enough words to build a valid 12-word mnemonic
# without shipping the full 2048-word BIP39 list.
SAMPLE_WORDS = [
    "abandon", "ability", "able", "about", "above", "absent",
    "absorb", "abstract", "absurd", "abuse", "access", "accident",
    "account", "accuse", "achieve", "acid", "acoustic", "acquire",
    "across", "act", "action", "actor", "actress", "actual",
]


