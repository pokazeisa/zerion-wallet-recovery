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


def build_valid_phrase(words, entropy_bytes):
    """Derive a checksum-correct mnemonic from entropy using the sample list."""
    digest = hashlib.sha256(entropy_bytes).digest()
    bits = "".join(format(byte, "08b") for byte in entropy_bytes)
    bits += format(digest[0], "08b")[: len(entropy_bytes) * 8 // 32]
    return " ".join(words[int(bits[i : i + 11], 2)] for i in range(0, len(bits), 11))


class Bip39ValidatorTests(unittest.TestCase):
    def setUp(self):
        self.validator = Bip39Validator(SAMPLE_WORDS)

    def test_accepts_checksum_valid_mnemonic(self):
        phrase = build_valid_phrase(SAMPLE_WORDS, bytes(16))
        report = self.validator.validate(phrase)
        self.assertTrue(report.valid, report.summary())
        self.assertEqual(report.word_count, 12)

    def test_rejects_bad_checksum_and_unknown_words(self):
        phrase = build_valid_phrase(SAMPLE_WORDS, bytes(16))
        words = phrase.split()
        words[-1] = "ability" if words[-1] != "ability" else "abandon"
        report = self.validator.validate(" ".join(words))
        self.assertFalse(report.valid)
        self.assertIn("checksum", report.summary())

        unknown = self.validator.validate("abandon " * 11 + "zzzz")
        self.assertFalse(unknown.valid)
        self.assertEqual(unknown.unknown_words, ["zzzz"])


class BackupScannerTests(unittest.TestCase):
    def setUp(self):
        self.validator = Bip39Validator(SAMPLE_WORDS)
        self.scanner = BackupScanner(self.validator)

    def test_scans_mixed_backup_file(self):
        phrase = build_valid_phrase(SAMPLE_WORDS, bytes(16))
        hex_key = hashlib.sha256(b"backup-sample").hexdigest()
        address = "0x" + "a" * 40
        content = "\n".join([
            "# wallet backup",
            phrase,
            hex_key,
            address,
            "not wallet material",
        ])
        with tempfile.TemporaryDirectory() as tmp:
            backup = Path(tmp) / "backup.txt"
            backup.write_text(content, encoding="utf-8")
            results = self.scanner.scan_paths([backup])

        kinds = [result.kind for result in results]
        self.assertEqual(kinds, ["mnemonic", "hex-key", "address"])
        self.assertTrue(all(result.valid for result in results))
        self.assertEqual(len(results[0].fingerprint), 12)

    def test_flags_invalid_mnemonic_line(self):
        results = self.scanner.scan_text("inline", "abandon " * 11 + "zzzz")
        self.assertEqual(len(results), 1)
        self.assertFalse(results[0].valid)
        self.assertIn("unknown words", results[0].detail)


if __name__ == "__main__":
    unittest.main()
