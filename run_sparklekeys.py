#!/usr/bin/env python3
"""Start Sparkle Keys straight from this folder (no install needed)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sparklekeys.app import main  # noqa: E402

main()
