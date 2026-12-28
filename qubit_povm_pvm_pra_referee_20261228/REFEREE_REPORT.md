# Referee report on *Minimum Bell-Setting Complexity for Qubit POVM–PVM Separation*

**Date.** 28 December 2026. **Version reviewed.** Commit `c5f71117`, a 33-page single-column manuscript. **Reviewer.** Claude Opus 5.6 (Anthropic), working in Claude Code, with three separate AI sub-reviews: prior art, a cold reading by a referee who had not seen earlier reviews, and an attempt to falsify the revised draft. No person outside the project was contacted.

**Assessment of the version reviewed.** The mathematics is correct. As it stood, I expected a request for major revision, or rejection for limited interest. The main theorem was presented as a structural fact without a consequence a reader could use, the closest literature was missing, the three-by-two example tolerated almost no noise, and the proof was hard to find in 33 pages.

**Assessment after the changes below.** Ready to submit, subject to the author decisions at the end. No review can guarantee acceptance.

## What was checked

| Check | Method | Result |
| --- | --- | --- |
| All proofs | Derived again by hand, then read adversarially by a sub-review of the revised text | No false statement found |
| Both sum-of-squares certificates | Exact arithmetic with separately written word reduction and elimination, one version reading the matrix from the TeX source | Identities exact, all pivots positive |
| Three-by-two values | Exact Born-rule computation; see-saw over general qubit POVMs and direct search over PVMs | POVM search reaches 3.477464, equal to the stated value. PVM search reaches 3.456696, below the bound 3.46 |
| CGLMP maximum | Exact enumeration of the local and relabeled-box maxima up to d = 8 and 6; exact strategy values up to d = 10; POVM see-saw for d = 2 to 5 | Agrees with the closed form to rounding error |
| General two-setting bound | 60 random three-outcome functionals | Never exceeded, attained in some cases |
| Lean | All 71 modules built from source, seven contract files checked, axioms of 866 public theorems audited | All pass; only `propext`, `Classical.choice` and `Quot.sound` occur |
| Bibliography | New entries checked against Crossref or arXiv, and the cited claims against the text of the sources | Two serious omissions, listed below |
| PDFs | Every page of the manuscript viewed | Two layout faults, fixed |

The searches are evidence and not proof. They are kept in [numerics](numerics/), with their output in [evidence](evidence/). [check_manuscript.py](checks/check_manuscript.py) reads the printed matrix, operator, pivots and figure data from the TeX source and compares them with the certificate file and the Lean literals.

## Findings and changes

### Significance

1. **The theorem now has consequences.** Section III derives them from the two-setting equality. Every two-setting qubit behavior is a mixture of relabeled two-outcome quantum behaviors. For any functional with local maximum L and relabeled Popescu–Rohrlich maximum R, the qubit maximum is at most L + (√2 − 1)(R − L). For the d-outcome CGLMP expression the qubit maximum is exactly 2 + (√2 − 1)d/(d − 1). Larger values certify Schmidt number at least three, at visibility 0.912, 0.881 and 0.865 for d = 3, 4 and 5.
2. **A more robust three-by-two example.** The CHSH term had weight ten, and the advantage was 0.025 on a scale of 28.9. With weight one the certified advantage is 0.0174 on a scale of 3.46 and survives 0.55% of white noise. The published figures are 0.25% for Vértesi and Bene and 0.036% for Zhu et al., who name noise tolerance as an open direction. The new functional has its own 12 × 12 integer certificate and its own Lean proof.

### Literature

3. **Moroder et al. (Phys. Rev. Lett. 111, 030501) was missing.** They obtained the d = 3 qubit value as a numerical upper bound in 2013. The previous text and cover letter presented this case as open except for a conjecture. A referee who knew that paper would have objected. The manuscript now claims an analytic proof at d = 3 and the values for larger d.
4. **The work on binary correlations was missing.** Kleinmann and Cabello and later papers study correlations that arise from two-outcome measurements. The two-setting theorem says that qubit correlations are of this kind. This also gives a consequence for the experiment of Hu et al., whose reported violation excludes all qubit models under its assumptions.
5. The software citation pointed to a commit without the new material and now points to one that contains it.

### Presentation

6. The manuscript is now 18 two-column pages in the journal's REVTeX format. The abstract and introduction begin with the question and the main result. Three figures that repeated the text were removed, and one figure of the CGLMP values was added.
7. Tightened proofs: why the circuit operator Ω is invertible, why an extremal commuting measurement is itself projective, and the dimension count for compatible variations.
8. The verification appendix states which parts of the written proof the Lean development replaces, and that Section III and the noise analysis are not formalized.

## Remaining risks

- Editors may still judge the result a specialized one. The consequences in Section III are the best answer to that.
- The proof is long for the journal, although each step is elementary.
- The manuscript discloses extensive use of AI tools. Some readers will look for errors for that reason. The Lean verification and the exact checks are the answer.
- The advantage at three settings remains small, and the text does not call it practical.
- No human expert has reviewed the proof.

## Decisions for the author

1. **Title.** I left it unchanged. A title that states the result would serve the paper better, for example *Projective measurements suffice for qubits in two-setting Bell experiments*.
2. **Archive for the code.** The manuscript cites a fixed GitHub commit. A Zenodo release would give it a DOI, which journals prefer. A release is permanent, so none was made.
3. **AI statement.** Please confirm that the description of the tools and their roles is accurate, especially for the sessions before November 2026.
