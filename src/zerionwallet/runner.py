"""Command line entry point for the offline wallet recovery toolkit."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List, Optional, Sequence

from .recovery import BackupScanner, Bip39Validator, ScanResult

