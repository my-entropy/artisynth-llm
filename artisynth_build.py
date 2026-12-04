#!/usr/bin/env python3
# Copyright (c) 2026, by the Authors: my-entropy
#
# This software is freely available under a 2-clause BSD license. Please see
# the LICENSE file in the ArtiSynth distribution directory for details.
"""
ArtiSynth build helpers: compile Java model files without Eclipse.

Mirrors the classpath and flags used by Makefile.base:
    javac -cp "classes;lib/*" -sourcepath src --release 8 -d classes
"""

import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def artisynth_home():
    return ROOT


def compile_java(java_file, output_dir=None, timeout=600):
    """Compile a single Java model file against ArtiSynth's classes and libs.

    Args:
        java_file: Path to the .java model file.
        output_dir: Where to write .class files (default: <repo>/classes).
        timeout: Compile timeout in seconds.

    Returns:
        (ok: bool, output: str)
    """
    java_file = Path(java_file)
    if not java_file.is_file():
        return False, "file not found: %s" % java_file

    out_dir = Path(output_dir) if output_dir else ROOT / "classes"
    out_dir.mkdir(parents=True, exist_ok=True)

    sep = os.pathsep
    classpath = "%s%slib/*" % (ROOT / "classes", sep)

    cmd = [
        "javac",
        "-J-Xms256m", "-J-Xmx1g",
        "-cp", classpath,
        "-sourcepath", str(ROOT / "src"),
        "--release", "8",
        "-encoding", "UTF-8",
        "-d", str(out_dir),
        str(java_file),
    ]

    try:
        proc = subprocess.run(
            cmd, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=timeout,
        )
    except FileNotFoundError:
        return False, "javac not found on PATH. Install a JDK (8 or later)."
    except subprocess.TimeoutExpired:
        return False, "compilation timed out after %ss" % timeout

    output = (proc.stdout or "") + (proc.stderr or "")
    return proc.returncode == 0, output
