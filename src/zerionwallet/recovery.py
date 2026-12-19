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
        cleaned = [w.strip().lower() for w in words if w.strip()]
        if not cleaned:
            raise WordlistError("wordlist is empty")
        self._index = {word: position for position, word in enumerate(cleaned)}
        self._words = tuple(cleaned)

    @classmethod
    def from_file(cls, path: Path) -> "Bip39Validator":
        text = Path(path).read_text(encoding="utf-8")
        return cls([line for line in text.splitlines() if line.strip()])

    @property
    def size(self) -> int:
        return len(self._words)

    def normalize(self, phrase: str) -> List[str]:
        return [part for part in MNEMONIC_SPLIT.split(phrase.strip().lower()) if part]

    def unknown_words(self, phrase: str) -> List[str]:
        return [word for word in self.normalize(phrase) if word not in self._index]

    def checksum_ok(self, words: Sequence[str]) -> bool:
        if len(words) not in VALID_WORD_COUNTS:
            return False
        try:
            positions = [self._index[word] for word in words]
        except KeyError:
            return False
        bits = "".join(format(position, "011b") for position in positions)
        entropy_bits = len(bits) - len(bits) // 33
        entropy = int(bits[:entropy_bits], 2).to_bytes(entropy_bits // 8, "big")
        digest = hashlib.sha256(entropy).digest()
        expected = format(digest[0], "08b")[: len(bits) - entropy_bits]
        return bits[entropy_bits:] == expected

    def validate(self, phrase: str) -> "MnemonicReport":
        words = self.normalize(phrase)
        unknown = [word for word in words if word not in self._index]
        count_ok = len(words) in VALID_WORD_COUNTS
        checksum_ok = count_ok and not unknown and self.checksum_ok(words)
        return MnemonicReport(
            word_count=len(words),
            unknown_words=unknown,
            count_ok=count_ok,
            checksum_ok=checksum_ok,
        )


@dataclass(frozen=True)
class MnemonicReport:
    word_count: int
    unknown_words: List[str]
    count_ok: bool
    checksum_ok: bool

    @property
    def valid(self) -> bool:
        return self.count_ok and not self.unknown_words and self.checksum_ok

    def summary(self) -> str:
        if self.valid:
            return f"valid mnemonic ({self.word_count} words)"
        if not self.count_ok:
            return f"invalid word count: {self.word_count}"
        if self.unknown_words:
            return "unknown words: " + ", ".join(self.unknown_words[:4])
        return "invalid checksum"


@dataclass
class ScanResult:
    source: str
    kind: str
    valid: bool
    detail: str
    fingerprint: str = ""
    extra: dict = field(default_factory=dict)

    def as_line(self) -> str:
        status = "OK" if self.valid else "FAIL"
        return f"{status}\t{self.kind}\t{self.source}\t{self.detail}"


class BackupScanner:
    """Batch-scan wallet backup files for mnemonics, keys and address lines."""

    MNEMONIC_HINT = re.compile(r"^[a-z]+(?:[\s,]+[a-z]+){11,23}$")
    HEX_KEY = re.compile(r"^[0-9a-fA-F]{64}$")
    ADDRESS = re.compile(r"^0x[0-9a-fA-F]{40}$")

    def __init__(self, validator: Bip39Validator, min_words: int = 12) -> None:
        self.validator = validator
        self.min_words = min_words

    def classify(self, line: str) -> Optional[str]:
        stripped = line.strip()
        if not stripped:
            return None
        if self.MNEMONIC_HINT.match(stripped.lower()):
            return "mnemonic"
        if self.HEX_KEY.match(stripped):
            return "hex-key"
        if self.ADDRESS.match(stripped):
            return "address"
        return None

    def fingerprint(self, value: str) -> str:
        digest = hashlib.sha256(value.strip().lower().encode("utf-8")).hexdigest()
        return digest[:12]

    def scan_line(self, source: str, line: str) -> Optional[ScanResult]:
        kind = self.classify(line)
        if kind is None:
            return None
        stripped = line.strip()
        if kind == "mnemonic":
            report = self.validator.validate(stripped)
            return ScanResult(
                source=source,
                kind=kind,
                valid=report.valid,
                detail=report.summary(),
                fingerprint=self.fingerprint(stripped),
                extra={"word_count": report.word_count},
            )
        if kind == "hex-key":
            return ScanResult(
                source=source,
                kind=kind,
                valid=True,
                detail="64 hex characters",
                fingerprint=self.fingerprint(stripped),
            )
        return ScanResult(
            source=source,
            kind=kind,
            valid=True,
            detail="address format",
            fingerprint=self.fingerprint(stripped),
        )

    def scan_text(self, source: str, text: str) -> List[ScanResult]:
        results: List[ScanResult] = []
        for line in text.splitlines():
            result = self.scan_line(source, line)
            if result is not None:
                results.append(result)
        return results

    def scan_paths(self, paths: Iterable[Path]) -> List[ScanResult]:
        results: List[ScanResult] = []
        for path in paths:
            target = Path(path)
            if not target.is_file():
                results.append(
                    ScanResult(
                        source=str(target),
                        kind="file",
                        valid=False,
                        detail="not a readable file",
                    )
                )
                continue
            text = target.read_text(encoding="utf-8", errors="replace")
            results.extend(self.scan_text(str(target), text))
        return results


def load_wordlist(path: Path) -> Bip39Validator:
    """Load a BIP39 wordlist from a file path and return a validator."""
    return Bip39Validator.from_file(path)
