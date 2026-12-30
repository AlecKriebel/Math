"""Collect the files for the Zenodo record in zenodo/files (reproducible archives).

Run after paper/build.sh:  python3 make_release.py
The PDF comes first in alphabetical order, because Zenodo previews the first file.
"""
import gzip
import hashlib
import io
import shutil
import tarfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "zenodo" / "files"
STEM = "kriebel-2026-nonintegrable-deformations-complex-surfaces"
VERSION = "v2.0"

SOURCE = ["paper/main.tex", "paper/build.sh"]
CHECKS = ["checks/README.md", "checks/requirements.txt", "checks/check_symbolic.py",
          "checks/check_ball_jets.py", "checks/check_elliptic_numeric.py", "checks/expected_output.txt"]

OUT.mkdir(parents=True, exist_ok=True)
for old in OUT.iterdir():
    old.unlink()
shutil.copyfile(ROOT / "paper/main.pdf", OUT / f"{STEM}-{VERSION}.pdf")

with open(OUT / f"source-{STEM}-{VERSION}.tar.gz", "wb") as raw, \
        gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as gz, \
        tarfile.open(fileobj=gz, mode="w", format=tarfile.USTAR_FORMAT) as tar:
    for name in SOURCE:
        data = (ROOT / name).read_bytes()
        info = tarfile.TarInfo(Path(name).name)
        info.size, info.mode = len(data), 0o755 if name.endswith(".sh") else 0o644
        tar.addfile(info, io.BytesIO(data))

with zipfile.ZipFile(OUT / f"verification-{STEM}-{VERSION}.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for name in CHECKS:
        info = zipfile.ZipInfo(name, (2026, 12, 30, 0, 0, 0))
        info.compress_type, info.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
        z.writestr(info, (ROOT / name).read_bytes())

lines = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}" for p in sorted(OUT.iterdir())]
(ROOT / "zenodo" / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
