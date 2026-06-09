"""Offline BIP39 format validation and batch scanning of wallet backups.

Everything in this module is deterministic and stdlib-only: no network access,
no randomness, and no embedded wordlists. A wordlist is supplied by the caller
as a file path so the toolkit stays small and auditable.
"""

from __future__ import annotations

