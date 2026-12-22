#!/usr/bin/env python3
"""Run every build and validation step in order; stop at the first failure."""
import subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
STEPS = [
    ["python3", "source/validate_math.py"],
    ["python3", "source/make_figures.py"],
    ["python3", "tests/check_figures.py"],
    ["python3", "source/make_map.py"],
    ["python3", "source/build.py"],
    ["python3", "tests/check_arithmetic.py"],
    ["python3", "source/build_pdfs.py"],
    ["python3", "tests/check_pdfs.py"],
    ["python3", "tests/validate_site.py"],
    ["node", "tests/checker.test.cjs"],
    ["python3", "tests/browser_check.py"],
]
for step in STEPS:
    print("==>", " ".join(step), flush=True)
    if subprocess.run(step, cwd=ROOT).returncode:
        sys.exit(f"FAILED: {' '.join(step)}")
print("All steps passed.")
