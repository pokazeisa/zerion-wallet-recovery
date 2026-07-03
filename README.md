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

