#!/usr/bin/env python3
"""Build the verification archive of the Zenodo record from committed files.

The archive keeps the repository's folder layout, so every script runs after
extraction exactly as it does in the repository.
"""
import argparse
import hashlib
from pathlib import Path
import subprocess
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NAME = "kriebel-2026-projective-measurements-suffice-verification-v2.1.0"
PROJECT = "qubit_povm_pvm_minimum_settings"
REFEREE = "qubit_povm_pvm_pra_referee_20261228"
CITED_COMMIT = "b2433dd4acb0"  # named in the manuscript's data citation
MATHEMATICS = [  # must be unchanged since that commit
    f"{PROJECT}/artifacts", f"{PROJECT}/run_all.sh", f"{PROJECT}/bell_lean/Bell",
    f"{PROJECT}/bell_lean/Bell.lean", f"{PROJECT}/bell_lean/validation",
    f"{PROJECT}/bell_lean/lakefile.toml", f"{PROJECT}/bell_lean/lake-manifest.json",
    f"{PROJECT}/bell_lean/lean-toolchain", f"{REFEREE}/checks",
    f"{REFEREE}/numerics", f"{REFEREE}/evidence",
    f"{REFEREE}/FIXED_STATE.md", f"{REFEREE}/THREE_PARTIES.md", f"{REFEREE}/FOUR_PARTIES.md",
]
INCLUDED = [
    f"{PROJECT}/artifacts", f"{PROJECT}/bell_lean", f"{PROJECT}/paper",
    f"{PROJECT}/run_all.sh", f"{PROJECT}/requirements.txt", f"{PROJECT}/.python-version",
    f"{PROJECT}/LICENSE", f"{PROJECT}/CITATION.cff",
    f"{PROJECT}/hardening_audit_20261024/run_replay.py",
    f"{PROJECT}/hardening_audit_20261024/test_run_replay.py",
    f"{PROJECT}/hardening_audit_20261024/MainEndpointProbe.lean",
    f"{PROJECT}/hardening_audit_20261024/verifier_probes/ReplayClosure.lean",
    f"{REFEREE}/FIXED_STATE.md", f"{REFEREE}/THREE_PARTIES.md", f"{REFEREE}/FOUR_PARTIES.md",
    f"{REFEREE}/checks", f"{REFEREE}/numerics", f"{REFEREE}/evidence",
    # The two PDFs are separate files of the Zenodo record.
    f":(exclude){PROJECT}/paper/main.pdf", f":(exclude){PROJECT}/paper/review.pdf",
]


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trial", action="store_true", help="allow uncommitted changes; not for publication")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    output = args.output or HERE / f"{NAME}{'-trial' if args.trial else ''}.zip"
    output.unlink(missing_ok=True)  # after a refused build no older archive may remain for the upload

    # Both folders, so that this also covers the PDFs and the LaTeX source, which are uploaded separately.
    changed = git("status", "--porcelain", "--untracked-files=no", "--", PROJECT, REFEREE)
    if changed and not args.trial:
        raise SystemExit(f"Commit these changes first:\n{changed}")
    drift = git("diff", "--name-only", CITED_COMMIT, "--", *MATHEMATICS)
    if drift:
        raise SystemExit(f"Differs from the commit cited in the manuscript:\n{drift}")

    members = {}
    for line in git("ls-files", "--stage", "-z", "--", *INCLUDED).split("\0"):
        if line:
            info, name = line.split("\t", 1)
            mode, blob = info.split()[:2]
            if mode not in {"100644", "100755"}:
                raise SystemExit(f"Not a regular file: {name}")
            path = ROOT / name
            if path.exists():
                data = path.read_bytes()
            else:  # a sparse checkout leaves committed files out of the folder
                data = subprocess.run(["git", "cat-file", "blob", blob], cwd=ROOT, check=True, capture_output=True).stdout
            members[name] = (int(mode, 8), data)
    for line in members[f"{PROJECT}/bell_lean/SHA256SUMS.txt"][1].decode().splitlines():
        digest, name = line.split("  ", 1)
        if hashlib.sha256(members[f"{PROJECT}/bell_lean/{name}"][1]).hexdigest() != digest:
            raise SystemExit(f"bell_lean/SHA256SUMS.txt is out of date for {name}; run refresh_repository_manifests.py")
    commit = "uncommitted trial build" if args.trial else git("rev-parse", "HEAD").strip()
    members["README.md"] = (0o100644, (HERE / "ARCHIVE_README.md").read_bytes())
    members["SOURCE.txt"] = (0o100644, f"https://github.com/AlecKriebel/Math\ncommit {commit}\n".encode())
    sums = "".join(f"{hashlib.sha256(data).hexdigest()}  {name}\n" for name, (_, data) in sorted(members.items()))
    members["SHA256SUMS.txt"] = (0o100644, sums.encode())

    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, (mode, data) in sorted(members.items()):
            entry = zipfile.ZipInfo(f"{NAME}/{name}", (1980, 1, 1, 0, 0, 0))
            entry.external_attr = mode << 16
            entry.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(entry, data)
    print(f"{output.name}: {len(members)} files, {output.stat().st_size} bytes, "
          f"SHA-256 {hashlib.sha256(output.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
