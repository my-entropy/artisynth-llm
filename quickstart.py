#!/usr/bin/env python3
# Copyright (c) 2026, by the Authors: my-entropy
#
# This software is freely available under a 2-clause BSD license. Please see
# the LICENSE file in the ArtiSynth distribution directory for details.
"""
Quick start helper for the ArtiSynth LLM Model Modifier.

Checks the google-genai dependency, then hands off API-key and connection
diagnostics to the tool itself, so nothing is duplicated here.
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def check_dependency():
    """Check that the google-genai package is installed."""
    print("Checking dependencies...")
    try:
        import google.genai  # noqa: F401
    except ImportError:
        print("\n  google-genai is NOT installed.")
        print("  Install it with:  pip install google-genai\n")
        return False
    print("  google-genai is installed\n")
    return True


def test_connection():
    """Delegate API-key and connection diagnostics to the modifier CLI."""
    print("Testing API connection (this also checks your API key)...\n")
    return subprocess.call(
        [sys.executable, str(ROOT / "artisynth_llm_modifier.py"),
         "--test-connection"]
    ) == 0


def main():
    print("=" * 70)
    print("ArtiSynth LLM Modifier - Quick Start")
    print("=" * 70 + "\n")

    if not check_dependency():
        return 1

    ok = test_connection()

    print("\n" + "=" * 70)
    print("Ready to go!" if ok else "Connection failed. Fix the issues above "
          "and re-run this script.")
    print("=" * 70 + "\n")

    print("Usage:")
    print("  python artisynth_llm_modifier.py <model.java> \"<modification>\"")
    print("  python artisynth_llm_modifier.py <model.java> \"<modification>\" --apply")
    print("  python artisynth_llm_gui.py        # graphical interface")
    print("\nSee README_ARTISYNTH_LLM.md for full documentation.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
