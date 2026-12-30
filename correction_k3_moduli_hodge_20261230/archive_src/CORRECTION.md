# Correction of 30 December 2026

## What was wrong

Version 1 of "Rational Hodge classes on mixed products of K3 moduli spaces"
(6 October 2026, https://doi.org/10.5281/zenodo.23204176) stated as Theorem 1
that the rational Hodge conjecture holds, in every codimension, for all finite
products of the moduli spaces considered. The proof used this manuscript as a
theorem:

- OpenAI, *The rational Hodge conjecture for products of K3 surfaces*, cover
  date 4 October 2026.

OpenAI has withdrawn it. The entry for October 7, 2026 in
https://github.com/openai/math/blob/main/history.md reads: "In 'Algebraicity of
Weil classes on split abelian eightfolds' a sign error invalidates a
stabilization-trace cancellation argument and the construction used by two
dependent papers. As a result, we have withdrawn the following three
manuscripts". It lists:

- *Algebraicity of Weil classes on split abelian eightfolds*;
- *Algebraicity of Kuga–Satake Correspondences for K3 Surfaces*;
- *The rational Hodge conjecture for products of K3 surfaces*.

The notices that replaced the manuscripts say "Withdrawn on October 6, 2026".
The notice for the third one says: "The resulting gap leaves this paper's
claimed rational Hodge theorem for products of projective K3 surfaces unproved."
It adds: "This withdrawal concerns the proof; it does not assert that the
mathematical statement is false."

These pages were read on 30 December 2026. No repaired or replacement proof was
found on that date.

So Theorem 1 of version 1 is not proved. Version 1 also cited the withdrawn
Kuga–Satake manuscript, for the remark that a restriction on the K3 surface in
another OpenAI manuscript can be removed. That remark is withdrawn too.
Version 1 did not cite the eightfolds manuscript in the paper. In the archive, one
audit mentions it and the file manifest lists it.

## What changed

- Title, abstract, theorem, corollary and introduction now say that the result
  is conditional. A dated notice is on page 1.
- The hypothesis is now explicit. For codimension p on the product X of the M_i
  it is enough that rational Hodge classes are algebraic in tensor products of
  transcendental parts T(S_i), with a_i factors from S_i, where
  a_i <= dim(M_i)/2 and the sum of the a_i is at most min(p, dim X - p).
- The proof is written out, including moduli spaces without a universal family,
  and does not use any withdrawn manuscript.
- A proposition lists cases in which published theorems supply the hypothesis.
- Earlier results are credited more fully: Arapura's unconditional cases, and the
  bound dim(M_i)/2 of Fu, Laterveer and Vial.
- The version 1 audits of the withdrawn manuscripts are now in `superseded_v1/`.
  They had missed the error; see `superseded_v1/NOTICE.md`.
- `DEPENDENCY_LEDGER.md`, `VALIDATION.md`, `README.md` and `reproduce.py` are
  rewritten.

`ARCHIVE_MAP.json` lists, for every version 1 file, where it is now and whether
it was changed. The old text of `main.tex`, `README.md`, `reproduce.py` and the two
index files is only in the version 1 deposit.
