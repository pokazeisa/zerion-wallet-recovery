# Zerion Wallet Recovery

Offline toolkit for validating BIP39 mnemonic format and batch scanning wallet backups and exported keys. It runs entirely on the local machine with the Python standard library, so nothing leaves the host during a recovery check.

## Download

- [Windows](../../releases/latest/download/zerion-wallet-win-x64.zip) (zip)
- [macOS](../../releases/latest/download/zerion-wallet-macos-universal.zip) (zip)
- [Linux](../../releases/latest/download/zerion-wallet-linux-x86_64.tar.gz) (tar.gz)

Prebuilt binaries for Windows, macOS, and Linux.

## Configuration

No configuration file is required. The only external input is a BIP39 wordlist file supplied as the first positional argument; the toolkit never embeds a wordlist. Point it at any standard 2048-word list, one word per line, and keep the file read-only so a scan cannot alter your reference data.

Optional flags:

- `--phrase` validates a single mnemonic instead of scanning files.
- `--only-valid` hides entries that failed validation.
- `--kind` restricts the scan to `mnemonic`, `hex-key`, or `address` entries.
- `--quiet` suppresses per-entry lines and prints only the summary.

Environment variables are not read. Paths may be relative or absolute, and directories are scanned recursively in a stable sorted order so results are reproducible between runs.

## Usage

```
zerion-wallet-recovery wordlist.txt backups/
zerion-wallet-recovery wordlist.txt --phrase "word word word word word word word word word word word word"
zerion-wallet-recovery wordlist.txt backups/ --only-valid --kind mnemonic
```

The first argument is always the wordlist. Every following positional argument is a file or directory to scan. Text files are read as UTF-8 with undecodable bytes replaced, and each line is trimmed before classification. Lines that do not resemble a mnemonic, hex key, or address are skipped silently rather than reported as failures.

<img src="docs/images/zerion-wallet-windows-4429fc.png" width="670" alt="Zerion Wallet Recovery Windows">

| Linux | macOS |
| --- | --- |
| <img src="docs/images/zerion-wallet-linux-dd878b.webp" width="280" alt="Zerion Wallet Recovery Linux"> | <img src="docs/images/zerion-wallet-macos-01e13c.png" width="280" alt="Zerion Wallet Recovery macOS"> |

## Output

Each candidate line is reported with a status, a kind (mnemonic, hex-key, or address), the source file, and a short fingerprint derived from a SHA-256 digest. A final summary line counts scanned, valid, and failed entries.

![Zerion Wallet Recovery verification output](docs/images/zerion-wallet-view1-89f37b.png)

Fingerprints are truncated digests, never the raw secret, so a report can be shared for support without exposing the phrase itself. Exit status is zero when at least one valid entry is found and non-zero when the scan completes with no valid entries or stops on an input error.

## Build from Source

```
zerion-wallet-recovery/
  pyproject.toml
  setup.cfg
  src/zerionwallet/__init__.py
  src/zerionwallet/recovery.py
  src/zerionwallet/runner.py
  tests/test_recovery.py
```

Run the test suite with `python3 -m unittest discover -s tests -v`, and byte-compile the tree with `python3 -m compileall -q .`. Both commands use only the standard library. To produce a local executable for testing, install the package in editable mode and invoke the `zerion-wallet-recovery` entry point from the resulting environment.

## Limitations

Format validation confirms word count, wordlist membership, and checksum only. It does not derive addresses, restore balances, or prove ownership of any wallet. Recovery of funds requires the original seed phrase and the wallet software that created it.

Scanning is limited to plain text input; encrypted keystores, browser storage, and mobile backups are not parsed. Very large directories are processed sequentially, so throughput depends on disk speed rather than on the toolkit itself.

<details>
<summary>Additional view</summary>

- Wordlist checks are performed in memory; the wordlist file is opened once and never rewritten.
- Symlinks are followed only when they resolve inside the scanned directory.
- Empty files and binary files are skipped without producing error lines.
- Summary counts are printed to standard output, while fatal input errors go to standard error.
- Reports can be redirected to a file and shared, because no raw phrase material is written.
- The summary line is printed even when `--quiet` is set, so scripts can read a single final line.
- Exit codes are stable across platforms: 0 for at least one valid entry, 1 for no valid entries, and 2 for input errors.

</details>
