#!/usr/bin/env python3
"""Check file hashes, run the finite checks of version 2 and build the paper.

This checks source integrity, a few finite counts and that the paper compiles.
It does not verify the proofs, and it says nothing about the Hodge conjecture.
"""
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
EPOCH = "1798588800"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    sums = json.loads((ROOT / "SHA256SUMS.json").read_text(encoding="utf-8"))
    for name, wanted in sums.items():
        path = ROOT / name
        if not path.is_file() or digest(path) != wanted:
            raise SystemExit(f"Source hash mismatch: {name}")
    compiler = shutil.which("tectonic")
    if not compiler:
        raise SystemExit("Tectonic is required on PATH.")
    version = subprocess.check_output([compiler, "--version"], text=True).strip()
    with tempfile.TemporaryDirectory(prefix="k3-moduli-v2-") as raw:
        work = Path(raw)
        shutil.copy2(ROOT / "main.tex", work / "main.tex")
        shutil.copytree(ROOT / "checks", work / "checks")
        check = subprocess.run([sys.executable, str(work / "checks" / "check_counts.py")],
                               cwd=work, capture_output=True, text=True)
        if check.returncode:
            raise SystemExit("Finite check failed: " + check.stdout + check.stderr)
        env = dict(os.environ, SOURCE_DATE_EPOCH=EPOCH, FORCE_SOURCE_DATE="1")
        build = subprocess.run([compiler, "--keep-logs", "main.tex"],
                               cwd=work, env=env, capture_output=True, text=True)
        if build.returncode:
            raise SystemExit(build.stdout + build.stderr)
        log = (work / "main.log").read_text(errors="replace")
        if "Overfull" in log or "undefined" in log.lower():
            raise SystemExit("Build has an overfull box or undefined reference")
        out = ROOT / "reproduced"
        out.mkdir(exist_ok=True)
        shutil.copy2(work / "main.pdf", out / "paper.pdf")
    report = {"python": platform.python_version(), "compiler": version,
              "SOURCE_DATE_EPOCH": EPOCH, "source_files_verified": len(sums),
              "finite_checks": "passed", "pdf_sha256": digest(out / "paper.pdf"),
              "scope": "source integrity, finite counts and compilation only"}
    (out / "reproduction.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
