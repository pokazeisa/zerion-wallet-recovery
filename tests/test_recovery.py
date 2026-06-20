"""Unit tests for offline mnemonic validation and backup scanning."""

import hashlib
import tempfile
import unittest
from pathlib import Path

from zerionwallet.recovery import BackupScanner, Bip39Validator

