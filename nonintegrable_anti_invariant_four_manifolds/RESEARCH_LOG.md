# Research log

Goal: replace version 1.0 of "Three anti-invariant classes on a nonintegrable
four-manifold" (Zenodo 10.5281/zenodo.23422055, 16 October 2026) by a stronger
version 2, if the stronger theorem survives independent checks. Times are EST.
Percentages are best guesses of progress toward a finished, checked version 2
that is ready for Alec's decision. They are not probabilities of truth.

## 2026-12-29 18:11 - start (5%)

- Starting hypothesis, from an earlier review session: for the Chen-Zhang
  structures on T^2 x S (modulus h + i, h real and nonconstant), h^-_J = 2g
  = b^+ - 1 although J is not integrable.
- Read version 1, its proof, logs and Zenodo archive, and Draghici-Li-Zhang
  (2013), Chen-Zhang I section 6.3 and II section 5.1, Lejmi-Upmeier v1.

## 2026-12-29 18:15 - own derivation (30%)

- The hypothesis is correct. The step that looked most fragile, a scalar
  second-order equation that is not self-adjoint, has a short proof: its
  bilinear form is coercive, because df ^ df = 0 removes the asymmetric part.
  Lax-Milgram then gives existence and uniqueness without discussing the
  adjoint. (The adjoint is the same operator with h replaced by -h.)
- Extension 1: h + i can be any smooth map tau from S to the upper half-plane.
  J_tau is integrable only if tau is constant.
- Extension 2: the same change of modulus over a disc in the base of an elliptic
  surface with chi(O_M) > 0 gives h^- = 2 p_g = b^+ - 1. The proof is an index
  count for a real-linear Cauchy-Riemann operator. This gives simply connected
  examples, E(n) with n >= 3.
- Extension 3: the ball-supported deformation of version 1 works on every compact
  complex surface with p_g >= 2.
- Comparison asked for by Chen-Zhang: the space of pseudoholomorphic (2,0)-forms
  has complex dimension g for tau = h + i, but g - 1 for some other tau.

## 2026-12-29 18:22 - checks (45%)

- `checks/check_symbolic.py`: 34 identities for undetermined functions, all pass.
- `checks/check_products_numeric.py`: on triangulated surfaces of genus 0, 1, 2, 3
  the first-order system has exactly 2g eigenvalues that tend to 0 (12 cases).
  The first mesh generator failed its own closed-surface assertion at genus 3
  (shared diagonals, then one ambiguous cell); fixed by splitting quadrilaterals
  at their centres and choosing grids for which the assertion holds.
- `checks/check_elliptic_numeric.py`: for chi(O_M) = 1, ..., 5 over CP^1 the
  Vekua-type system has 2(chi - 1) = 2 p_g solutions (15 cases).

## 2026-12-29 18:27 - first full draft of version 2 (60%)

- `paper/main.tex`, 9 pages. Three independent AI reviews are running: one was
  given only the statements, two were given an anonymous copy of the text without
  the sections on checks, AI use and version history. A separate literature check is running.

## 2026-12-29 18:36 - reviews 1 and 2 (70%)

- Review 1 saw only the statements and proved all three independently. Review 2 confirmed
  Sections 2 to 4 line by line and found one false side remark and several
  gaps in the wording. All fixed. Details in `reviews/REVIEWS.md`.

## 2026-12-29 18:44 - review 3 and a sharper third theorem (80%)

- Review 3 found no error in the theorems, one missing reference (Hind-Tomassini) and
  two side remarks to correct.
- New: the deformation inside a ball can be chosen with h^- = 3 exactly for every
  p_g >= 2, not only p_g = 2. Mechanism: to first order in eps, a further class
  gives a compactly supported form r G with G the (1,1)-part of d(Im f) ^ dv, which
  must pair to zero with all exact (1,1)-forms. G vanishes only on the three-dimensional
  space that survives anyway. Bumps at finitely many points and test functions near each
  point exclude all other classes at once.
- With the openness theorem of Donaldson (Draghici-Li-Zhang, Theorem 5.4)
  the structures are almost Kähler when b_1 is even.
- `check_symbolic.py` now has 42 checks and covers the new proof. Two new reviews
  are running: one sees only the new statement, the other the full text.

## 2026-12-29 18:52 - final reviews, literature check, release files (90%)

- Review 4 saw only the new statement of Theorem 1.5 and proved it independently, with the same
  mechanism. Review 5 checked the full text and confirmed all theorems. It found two wrong side sentences and
  several gaps in the wording. All fixed.
- Literature check finished, see `reviews/LITERATURE.md`. No earlier valid result found. One open point: a preprint by
  J. Borsotti, registered on 28 December 2026 with a similar title, could not be read. Its content is unknown.
  Decision: do not publish or announce version 2 before it has been read.
- `paper/main.pdf` has 12 pages; every page was looked at. 42 symbolic checks and both numerical checks pass.
- `zenodo/` has the files and draft metadata. Nothing was deposited.
- The remaining 10%: read that preprint, adjust credit and claims if necessary, confirm with Alec that OpenAI Codex
  is the right name for the tool used for version 1, and publish.

## 2026-12-30 09:00 - Theorem 1.2 is not new (55%)

- Alec supplied the preprint by J. Borsotti (28 December 2026, 63 pages). Its Theorem A is our
  Theorem 1.2 in the same generality and with the same proof. Its Corollaries 2 and 3 and Theorem 5 contain Proposition 3.4.
  Its Theorem B realises every value of h^- on torus bundles. Ours was found independently one day later.
- It credits version 1 of this paper with the negative answer to the Draghici-Li-Zhang question.
- Not contained there: Theorem 1.3 (elliptic surfaces with singular fibres) and Theorem 1.5 (h^- = 3 after a
  change inside a ball, for every complex surface with p_g >= 2). Comparison in `reviews/LITERATURE.md`.
- The task said to stop in this case and not to write around the earlier result. The draft is therefore frozen and
  nothing was pushed, deposited or announced. Alec decides whether to rebuild version 2 around Theorem 1.5 and Theorem 1.3,
  with Theorem 1.2 cited from Borsotti.
- The estimate drops from 90% because such a version needs a new title, abstract, introduction and Section 3, and another review.

## 2026-12-30 09:17 - version 2 rebuilt around the two remaining theorems (95%)

- Alec decided to rebuild version 2 around the results that are not in Borsotti's preprint, and said that OpenAI Codex
  was used for version 1. The archive of version 1 confirms Codex; the exact model is not recorded, so the paper does not name one.
- New title: "Nonintegrable deformations of complex surfaces with large anti-invariant cohomology". Theorem 1.2: h^- = 3
  after a change inside a ball, for every compact complex surface with p_g >= 2. Theorem 1.3: h^- = 2 p_g = b^+ - 1 on elliptic
  surfaces with chi(O_M) > 0. The product theorem and the proposition on (2,0)-forms on T^2 x S are gone; the introduction credits Borsotti.
- Checks: 38 symbolic checks pass. New `check_ball_jets.py`: for random deformation polynomials only the three known forms solve
  the equation order by order (three seeds, Taylor polynomials up to degree 8). The count on elliptic surfaces is unchanged (15 cases).
- Review 6, a new reviewer with the full text and Borsotti's text: both theorems confirmed, no gap; corrections of credit and wording made.
- `paper/main.pdf` has 11 pages; every page was looked at. Release files and draft Zenodo metadata are in `zenodo/`. Nothing was deposited.
- The remaining 5%: Alec's decision on the Zenodo version, and a human reading of the proofs.

## 2026-12-30 09:28 - version 2.0 published on Zenodo (100% of this version)

- Alec approved publication on the condition that the results Borsotti cites from version 1 are still in the paper. Checked:
  Borsotti cites nonintegrable structures with at least three anti-invariant classes on the product of a genus-two curve and an
  elliptic curve. This surface has p_g = 2, so Theorem 1.2 contains the statement, with h^- = 3 exactly. The fixed classes of version 1 are those of
  alpha, beta and gamma in Section 3. Only the explicit function eps rho x^2 / 2 of version 1 and its direct computation of nonintegrability are not
  repeated; they stay in version 1.0, whose DOI Borsotti cites and which is unchanged.
- Published with `zenodo_deposit_tool` as a new version of record 23422055: 10.5281/zenodo.25796276, all versions 10.5281/zenodo.23422054.
  Receipt in `zenodo/publication-receipt-v2.0.json`.
- The two archives were renamed before the upload, with the same content, so that Zenodo previews the PDF.
- Not done: GitHub release, website, journal submission. Still open: a human reading of the proofs.
