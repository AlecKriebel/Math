# Changes from the published version

Published: version 1, 6 October 2026, https://doi.org/10.5281/zenodo.23204176.
Published: version 2, 30 December 2026, https://doi.org/10.5281/zenodo.25814470.

## The claim

| | Version 1 | Version 2 |
|---|---|---|
| Title | Rational Hodge classes on mixed products of K3 moduli spaces | The same, with "a conditional transfer from products of K3 surfaces" added |
| Main theorem | The rational Hodge conjecture holds for every finite product of these moduli spaces | It holds **if** certain Hodge classes on products of the K3 surfaces are algebraic |
| Main input | OpenAI's "The rational Hodge conjecture for products of K3 surfaces", taken as proved | An explicit hypothesis. The manuscript is withdrawn and not used |
| Notice | None | Dated notice on page 1 that says what was withdrawn, when and why |

## The paper

1. **Title, abstract, theorem and introduction** say that the result is conditional.
2. **The hypothesis is explicit.** For codimension p on X = ∏ M_i it concerns only
   rational Hodge classes in tensor products of the transcendental parts T(S_i),
   with a_i ≤ dim(M_i)/2 factors from S_i and at most min(p, dim X − p) factors in
   all. Version 1's transfer (its Proposition 2 with Bülles's bound) needed every
   codimension on the mixed products with exponents up to dim M_i.
3. **The proof is written out**, including moduli spaces without a universal
   family. Version 1 cited Bülles for this step.
4. **Special cases that are known** are listed with proofs and citations
   (Proposition 6). The clearest one: for a very general polarized K3 surface S,
   the result holds without a hypothesis for all such X of dimension at most 40.
   These follow from published theorems and are not claimed as new.
5. **Credit.** Section 2 says that Arapura's 2006 lemma and Bülles's theorem
   together already give the conditional statement. It also credits two things that
   version 1 did not mention: Arapura's unconditional cases, and the bound
   dim(M_i)/2 of Fu, Laterveer and Vial (2021). Only the form of the hypothesis for
   each codimension is added. Section 2 and Section 4 also say that a preprint by
   Floccari and Fu (July 2026) already treats many mixed products of this kind.
   Unrefereed posts that claim further cases are named and marked as not checked.
6. **Removed:** the remark that the withdrawn Kuga–Satake manuscript removes the
   restriction on the surface in OpenAI's quadratic-locus manuscript.
7. **AI statement:** now names what was done for this version, and says that version
   1's automated checks missed the error.

## The archive

1. New `CORRECTION.md`. New `README.md`, `DEPENDENCY_LEDGER.md` and
   `VALIDATION.md`, without the claim.
2. The version 1 audits of the withdrawn manuscripts are in `superseded_v1/`, each
   with a banner. `NOTICE.md` there names the two audits that accepted the wrong step.
3. The two version 1 notes on the transfer were already conditional. They are kept,
   with a note at the top.
4. New `checks/check_counts.py` for the counts used in the paper and for the example
   of three CM abelian surfaces at the end of Section 4. The old checks
   concern OpenAI manuscripts that version 2 does not use. They are in
   `superseded_v1/checks/`.
5. `ARCHIVE_MAP.json` says where each version 1 file went.

## The Zenodo record

New title, version number, description that opens with the correction, updated
references with the withdrawn items marked, and related identifiers. The keywords
"Kuga–Satake" and "Tate twists" are gone; "conditional result" and "correction" are
new.
