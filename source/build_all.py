#!/usr/bin/env python3
"""Run every build and validation step in order; stop at the first failure."""
import subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
PYTHON = sys.executable
STEPS = [
    [PYTHON, "source/validate_math.py"],
    [PYTHON, "source/make_figures.py"],
    [PYTHON, "tests/check_figures.py"],
    [PYTHON, "source/make_map.py"],
    [PYTHON, "source/build.py"],
    [PYTHON, "tests/check_arithmetic.py"],
    [PYTHON, "source/build_pdfs.py"],
    [PYTHON, "tests/check_pdfs.py"],
    [PYTHON, "tests/validate_site.py"],
    ["node", "tests/checker.test.cjs"],
    [PYTHON, "tests/browser_check.py"],
]
for step in STEPS:
    print("==>", " ".join(step), flush=True)
    if subprocess.run(step, cwd=ROOT).returncode:
        sys.exit(f"FAILED: {' '.join(step)}")
print("All steps passed.")
