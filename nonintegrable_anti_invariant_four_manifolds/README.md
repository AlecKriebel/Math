# Nonintegrable deformations of complex surfaces with large anti-invariant cohomology

Version 2 of the preprint "Three anti-invariant classes on a nonintegrable
four-manifold" (version 1.0: [10.5281/zenodo.23422055](https://doi.org/10.5281/zenodo.23422055)).
Author: Alec Kriebel, [ORCID 0009-0001-9320-500X](https://orcid.org/0009-0001-9320-500X).

Published on Zenodo on 30 December 2026:
version 2.0 [10.5281/zenodo.25796276](https://doi.org/10.5281/zenodo.25796276),
all versions [10.5281/zenodo.23422054](https://doi.org/10.5281/zenodo.23422054).
The paper has been checked by AI reviewers only, not by a human referee.

## Results

Draghici, Li and Zhang conjectured that an almost complex structure J on a
compact four-manifold is integrable whenever its anti-invariant cohomology has
dimension h^-_J at least 3 (Q. J. Math. 64 (2013), Conjecture 2.5). Version 1
gave a counterexample. The paper proves:

1. On every compact complex surface with p_g >= 2 the complex structure is a smooth
   limit of nonintegrable structures that differ from it only in a ball and have
   h^- = 3. If the surface is Kähler, these structures are almost Kähler.
2. On every elliptic surface M with chi(O_M) > 0, a change of the modulus of the
   fibres over a disc in the base gives nonintegrable almost Kähler structures with
   h^- = 2 p_g = b^+ - 1, the largest value that a tamed structure can have. The
   surfaces E(n), n >= 3, are simply connected examples.

For products T^2 x S and torus bundles the bound b^+ - 1 is attained as well. That is a
theorem of J. Borsotti ([10.13140/RG.2.2.31389.35040](https://doi.org/10.13140/RG.2.2.31389.35040),
28 December 2026) and is not claimed here. See [reviews/LITERATURE.md](reviews/LITERATURE.md).

## Contents

- `paper/`: `main.tex`, `main.pdf`, and `build.sh` (needs [Tectonic](https://tectonic-typesetting.github.io)).
- `checks/`: one symbolic check and two computations, see [checks/README.md](checks/README.md).
- `reviews/`: summaries of the AI reviews and of the literature check, with what was changed.
- `zenodo/`: metadata, publication receipt and files of the Zenodo record; `make_release.py` makes the files.
- `RESEARCH_LOG.md`: what was done and when.

Text and programs are licensed under CC BY 4.0, like version 1.0.
