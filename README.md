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

