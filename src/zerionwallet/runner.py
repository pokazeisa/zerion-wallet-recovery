"""Command line entry point for the offline wallet recovery toolkit."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List, Optional, Sequence

from .recovery import BackupScanner, Bip39Validator, ScanResult


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="zerion-wallet-recovery",
        description="Offline BIP39 validation and batch scanning of wallet backups.",
    )
    parser.add_argument(
        "wordlist",
        type=Path,
        help="path to a BIP39 wordlist file (one word per line)",
    )
    parser.add_argument(
        "backups",
        nargs="*",
        type=Path,
        help="backup files to scan; omit to read lines from standard input",
    )
    parser.add_argument(
        "--phrase",
        default=None,
        help="validate a single mnemonic phrase instead of scanning files",
    )
    parser.add_argument(
        "--only-valid",
        action="store_true",
        help="print only entries that passed validation",
    )
    return parser


def collect_results(args: argparse.Namespace, validator: Bip39Validator) -> List[ScanResult]:
    if args.phrase is not None:
        report = validator.validate(args.phrase)
        return [
            ScanResult(
                source="phrase",
                kind="mnemonic",
                valid=report.valid,
                detail=report.summary(),
            )
        ]
    scanner = BackupScanner(validator)
    if args.backups:
        return scanner.scan_paths(args.backups)
    text = sys.stdin.read() if not sys.stdin.isatty() else ""
    return scanner.scan_text("stdin", text)


def format_report(results: Sequence[ScanResult]) -> str:
    if not results:
        return "no candidate wallet material found"
    lines = [result.as_line() for result in results]
    ok = sum(1 for result in results if result.valid)
    lines.append(f"scanned={len(results)} valid={ok} failed={len(results) - ok}")
    return "\n".join(lines)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        validator = Bip39Validator.from_file(args.wordlist)
    except (OSError, ValueError) as exc:
        print(f"error: cannot load wordlist: {exc}", file=sys.stderr)
        return 2
    results = collect_results(args, validator)
    if args.only_valid:
        results = [result for result in results if result.valid]
    print(format_report(results))
    return 0 if all(result.valid for result in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
