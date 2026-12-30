# Dependency ledger, version 2

30 December 2026. Item numbers refer to `main.tex`. "Published" means published
in a refereed journal. The version 1 ledger is in `superseded_v1/`.

## The open hypothesis

**A(a):** every rational Hodge class in the tensor product of the T(S_i)^{a_i} is
algebraic on the product of the S_i^{a_i}. Theorem 1 needs this for
a_i <= dim(M_i)/2 and |a| <= min(p, dim X - p). It is a hypothesis, not a cited
theorem. Version 1 took it from a manuscript that is now withdrawn.

## Inputs of Theorem 1 and Corollary 2

| Input | Used for | Status |
|---|---|---|
| Bülles, Theorem 0.1, its proof and Remark 2.1 | the class of moduli spaces; writing the diagonal through powers of S | published |
| Markman, Lemma 4 | formula for the class of the diagonal; its hypotheses are checked in the proof of Lemma 4 of the paper, for sheaves, twisted sheaves and stable objects | published |
| Markman, Section 3 | a projective bundle over M that carries a universal family | published |
| Arapura, *Hodge cycles on some moduli spaces*, Lemma 3.12 | T(S) is the smallest Hodge substructure of H^2(S) whose complexification contains H^{2,0}(S); irreducibility follows (standard) | arXiv paper |
| Grothendieck–Riemann–Roch, hard Lefschetz, Künneth, Lefschetz (1,1) | standard | textbook |

## Inputs of Proposition 6 (special cases)

| Case | Input | Status |
|---|---|---|
| (a) | Lefschetz (1,1) theorem | textbook |
| (b) | Buskin, Theorem 1.1 and its Corollary; Huybrechts, Corollary 0.4; Witt cancellation | published |
| (c), CM field | Varesco, Corollary 2.3, which reproves a result of Ramón Marí and uses Buskin and Huybrechts | published |
| (c), quadratic condition | Floccari, Theorem 5.11; for Kummer surfaces already Arapura, Proposition 3.14 | published; arXiv paper |
| (d) | Zarhin, Theorem 2.2.1; Arapura, Theorem 3.16 and Lemma 3.17 | published; arXiv paper |

The number of Zarhin's theorem is taken from the citations in Arapura and in
Varesco; the original article was not read.

## Cited, but not used in any proof

- Fu, Laterveer and Vial, Theorem 1.1 (published): the motive of M is a summand of
  twists of the motive of S^k with k = dim(M)/2, for primitive v and v-generic
  sigma. Credited in Section 2 for that bound.
- Arapura, *Motivation for Hodge cycles*, Lemma 4.2 and Theorems 7.4 and 7.8
  (published): the general conditional transfer. Credited in Section 2.
- Arapura, *Hodge cycles on some moduli spaces*, Theorems 5.4 and 5.7(3) and
  Proposition 4.6: earlier conditional transfers. Corollaries 3.19, 5.5 and 5.8:
  earlier unconditional cases.
- Varesco, Lemma 1.2 (published): for powers of one K3 surface, only tensor powers
  of T(S) matter. Theorem 2.16: the determinant class.
- Marian and Zhao (published): the diagonal formula for stable objects on untwisted
  K3 surfaces. Page 4 also describes the projective bundle that carries a universal
  object.
- Floccari, Fu and Zhang, Theorem 3.1 and Proposition 3.2 (published): the diagonal
  formula and its decomposition through powers of S for stable twisted objects, with a
  universal family.
- Markman, *Integral generators for the cohomology ring*, Proposition 24 (published):
  the diagonal formula for sheaves without a universal family, in cohomology.
- Floccari and Fu, arXiv:2607.07528v2, Theorem 13.2 and Corollary 13.4: the Hodge
  conjecture for many mixed products of K3 surfaces and varieties of K3^[n] type over
  different surfaces. Preprint, first posted in July 2026, not checked.
- The three withdrawn OpenAI manuscripts, in the correction notice and Section 2.
- OpenAI, *Algebraic Kuga–Satake correspondences and Hodge conjectures on a K3
  quadratic locus*: unrefereed, not withdrawn as of 30 December 2026. Named in
  Section 2 because its Corollary 9.5 is a related statement.
- OpenAI, *The rational Hodge conjecture for CM abelian varieties*: unrefereed, not
  withdrawn as of 30 December 2026, not checked. Named at the end of Section 4.
- Lekili and Sheridan, arXiv:2610.30976v2: independent account of the error.
- Four unrefereed rStation posts, named in Section 4. Three claim further cases and
  were not checked. For the fourth (paper 6, Section 5.2) one computation was
  repeated, see the end of this file.

## Details in the sources

- Bülles's proof starts from a quasi-universal family. If its multiplicity is
  larger than 1, the diagonal formula he quotes fails as written. Markman's
  Section 3 gives the needed normalization. The paper works on a projective
  bundle over M instead (Lemma 4 and Remark 5). His theorem is not affected.
- Bülles's bound 1 <= k <= dim M does not cover zero-dimensional M. The paper
  treats that case directly.

One statement was left out on purpose. The arXiv version of Ramón Marí's article
(math/0505357v1, Proposition 2.18) states the Hodge conjecture for arbitrary
products of abelian varieties of dimension at most 2. Its proof reduces to pairs of
factors. That step fails for some triples of CM abelian surfaces: every pair has
independent Hodge groups, but the Hodge group of the triple has dimension 4, not 6.
This was already described in rStation paper 6, Section 5.2, and
`checks/check_counts.py` repeats the computation. It shows a gap in the proof, not
that the statement is false. The journal version was not read. The paper does not use
the statement.
