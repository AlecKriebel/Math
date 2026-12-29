# Referee report on *Projective measurements suffice for qubit pairs in two-setting Bell experiments*

**Date.** 28 December 2026. **Version reviewed.** Commit `c5f71117`, a 33-page single-column manuscript titled *Minimum Bell-Setting Complexity for Qubit POVM–PVM Separation*. **Reviewer.** Claude Opus 5.6 (Anthropic), working in Claude Code, with three separate AI sub-reviews: prior art, a cold reading by a referee who had not seen earlier reviews, and an attempt to falsify the revised draft. No person outside the project was contacted.

**Assessment of the version reviewed.** The mathematics is correct. As it stood, I expected a request for major revision, or rejection for limited interest. The main theorem was presented as a structural fact without a consequence a reader could use, the closest literature was missing, the three-by-two example tolerated almost no noise, and the proof was hard to find in 33 pages.

**Assessment after the changes below.** Ready to submit, subject to the author's confirmation of the AI statement. No review can guarantee acceptance.

## What was checked

| Check | Method | Result |
| --- | --- | --- |
| All proofs | Derived again by hand, then read adversarially by a sub-review of the revised text | No false statement found |
| Both sum-of-squares certificates | Exact arithmetic with separately written word reduction and elimination, one version reading the matrix from the TeX source | Identities exact, all pivots positive |
| Three-by-two values | Exact Born-rule computation; see-saw over general qubit POVMs and direct search over PVMs | POVM search reaches 3.477464, equal to the stated value. PVM search reaches 3.456696, below the bound 3.46 |
| CGLMP maximum | Exact enumeration of the local and relabeled-box maxima up to d = 8 and 6; exact strategy values up to d = 10; POVM see-saw for d = 2 to 5 | Agrees with the closed form to rounding error |
| General two-setting bound | 60 random three-outcome functionals | Never exceeded, attained in some cases |
| Four-party example | Proof derived again by hand and by separate sub-reviews; exact check; two searches over projective strategies, and a numerical bound that covers all of them | For the functional 2T + S of [FOUR_PARTIES.md](FOUR_PARTIES.md), projective strategies reach 6.6102 and at most 6.611, and the strategy of the paper reaches 6.6569 |
| Fixed-state example | Proof derived again; exact check; numerical search | On Φ⁺, projective measurements reach at most 7/√6 ≈ 2.8577 and the strategy of the paper 51√2/25 ≈ 2.8850, see [FIXED_STATE.md](FIXED_STATE.md) |
| Three-party example | Two proofs of the projective bound with programs in exact arithmetic, by different methods; numerical searches with separately written programs | Projective strategies reach at most 14.7318 (14.7316 found), and one with a three-outcome measurement reaches 14.7994, see [THREE_PARTIES.md](THREE_PARTIES.md). The paper states weaker bounds, 14.77 and 14.79 |
| Lean | All 71 modules built from source, seven contract files checked, axioms of 866 public theorems audited | All pass; only `propext`, `Classical.choice` and `Quot.sound` occur |
| Bibliography | New entries checked against Crossref or arXiv, and the cited claims against the text of the sources | Two serious omissions, listed below |
| PDFs | Every page of the manuscript viewed | Two layout faults, fixed |

The searches and the numerical bound for four parties are evidence and not proof. They are kept in [numerics](numerics/), together with the second proof for three parties, and their output is in [evidence](evidence/). [check_manuscript.py](checks/check_manuscript.py) recomputes the printed two-setting bound, certificate, strategies, CGLMP values, examples of Section XI and figure data from the TeX source, and compares the matrix with the certificate file and the Lean literals. Its header lists what it does not cover.

## Findings and changes

### Significance

1. **The theorem now has consequences.** Section III derives them from the two-setting equality. Every two-setting qubit behavior is a mixture of relabeled two-outcome quantum behaviors. For any functional with local maximum L and relabeled Popescu–Rohrlich maximum R, the qubit maximum is at most L + (√2 − 1)(R − L). For the d-outcome CGLMP expression the qubit maximum is exactly 2 + (√2 − 1)d/(d − 1). Larger values certify Schmidt number at least three, at visibility 0.912, 0.881 and 0.865 for d = 3, 4 and 5.
2. **A more robust three-by-two example.** The CHSH term had weight ten, and the advantage was 0.025 on a scale of 28.9. With weight one the certified advantage is 0.0174 on a scale of 3.46 and survives 0.55% of white noise. The published figures for three settings against two are 0.25% for Vértesi and Bene, compared with projective measurements on the same state, and 0.036% for Zhu et al., who name noise tolerance as an open direction. The new functional has its own 12 × 12 integer certificate and its own Lean proof.

### Literature

3. **Moroder et al. (Phys. Rev. Lett. 111, 030501) was missing.** They obtained the d = 3 qubit value as a numerical upper bound in 2013. The previous text and cover letter presented this case as open except for a conjecture. A referee who knew that paper would have objected. The manuscript now claims an analytic proof at d = 3 and the values for larger d.
4. **The work on binary correlations was missing.** Kleinmann and Cabello and later papers study correlations that arise from two-outcome measurements. The two-setting theorem says that qubit correlations are of this kind. This also gives a consequence for the experiment of Hu et al., whose reported violation excludes all qubit models under its assumptions.
5. The software citation pointed to a commit without the new material. It now gives the Zenodo DOI that always opens the latest version, and a commit that contains the material.

### Presentation

6. The manuscript is now 20 two-column pages in the journal's REVTeX format. The abstract and introduction begin with the question and the main result. Three figures that repeated the text were removed, and one figure of the CGLMP values was added.
7. Tightened proofs: why the circuit operator Ω is invertible, why an extremal commuting measurement is itself projective, and the dimension count for compatible variations.
8. The verification appendix states which parts of the written proof the Lean development replaces, and that Section III, the noise analysis and the examples of Section XI are not formalized.

## Second review, 29 December 2026

After these changes were merged, three new AI sub-reviews examined them from scratch. One attacked the files, checks and Zenodo tool, one read the paper as a hostile referee, and one tried to falsify the mathematics. None found a wrong theorem, proof step or computed number. They found the following errors in my text and tools. All are corrected, and the author has approved a new title.

| Finding | Correction |
| --- | --- |
| The title and the abstract did not say that the theorem concerns two parties. For four parties the same statement is false: see the [proof](FOUR_PARTIES.md) and its [exact check](checks/four_parties.py). | The title now says “qubit pairs”, and the abstract, the Main Theorem, the corollary on the minimum, the cover letter and the deposit text name two parties. |
| The abstract said that 0.55% is a larger noise tolerance than reported for earlier functionals. Gómez et al. reach 1.55% with four settings against three. | The claim is removed. Section X cites that result and limits the comparison to three settings against two. |
| The abstract gave the value of one strategy, 3.468, with the noise tolerance of the other. | It now gives 3.477, the value to which the tolerance belongs. |
| Kleinmann and Cabello, and Miao et al., had numerical values for CGLMP at d = 3 and 4 that the text did not mention. A lemma was already contained in work of Bierhorst. | All are cited, with what they show. A preprint of November 2026 by Rout, Horodecki and Bhattacharya is also cited. |
| Several sentences were imprecise, for example on whose outcomes steer which qubit, and one letter stood for two kinds of operators. | Reworded. The discrimination operators have a letter of their own, ω. |
| The wide matrix in Appendix A left large gaps on the page before it. | It is now Table I. |
| The manuscript checker compared only part of the printed numbers. | Rewritten to evaluate the printed formulas, and extended after the check described below. |
| The notes on the Zenodo tool said that asking twice for a new version returns the same draft, but Zenodo refuses the second request. The files prepared for marking the four old records would have been refused by the tool. | The notes are corrected. A new command, `add-link`, adds one link to a record and changes nothing else. |
| Some Lean notes and the archive instructions were out of date or unclear about what is formalized. | Updated. Section III, the noise analysis and the four-party proposition are proved only in the text. |

### Check of these corrections

Two further AI sub-reviews then examined the corrections, one the mathematics, the text and the citations, the other the Zenodo tool and the archive. A third examined the result. They found no error in the mathematics of the paper, and two of them derived the four-party proof again. They found the following errors, which are corrected.

| Finding | Correction |
| --- | --- |
| This report claimed too much for the manuscript checker. Its test had covered only eight passages, and the checker accepted wrong numbers in the trine example, in the lemma and the theorem behind the two-setting bound, and in one coefficient of the CGLMP proof. | The checker now covers them, and also the relation signs, the numbers of settings and the ranges of d in the main statements. A test altered each number, sign and relation sign in the abstract, the Main Theorem, the CGLMP formula in the introduction, the trine example, Sections III and X, Appendix A and Fig. 1, one at a time. The checker refused 1,039 of these 1,141 alterations. None of the 102 it accepted is a value computed in the paper. They are labels and their assignment to outcomes, figure layout, values and outcome numbers quoted from other papers, two comparisons inside one proof, and the range, matrix size and sign in the two-angle formula. The test did not alter numbers written as words, which the checker does not read. |
| One sentence of Section III lacked the restriction to two settings. The wording on the work of Bierhorst and of Schwarz et al. was not exact. | Reworded. |
| The discussion did not mention that Grandjean et al. (2012) found numerically a small advantage of generalized measurements for three seven-level systems with two settings each. My first correction left out that this holds only for a fixed state. | Cited, with the remark that another state of these dimensions violates the same inequality more strongly. It is consistent with the theorem, which concerns two qubits. |
| The discussion called the case of more than two parties unsettled, although the verification files contain a proof that the equality fails for four. | The paper now states and proves the result, in Section XI. |
| My new letter J for the discrimination operators was already the metric in Section VII. | They are now called ω. |
| The archive script accepted outdated or uncommitted files, and a trial archive could have been uploaded by mistake. | It now stops in the first case, and trial archives have a different name. |
| The Zenodo tool could report success although a record had been changed on the website in the meantime. `publish` ignored fields added on the website after the last upload, and at first also a changed DOI or publisher. | These cases now stop with an explanation. |
| The instructions for publishing on Zenodo did not say that the title was still open. | They then began with that. |

Continuous integration passed on commit `8c12d735`, which has all these corrections except the new title and Section XI ([run 52468106327](https://github.com/AlecKriebel/Math/actions/runs/52468106327)): exact suite, both PDFs, the upload archive, all Lean modules and contracts from source, the axiom audit and the kernel replay.

## Third review, 29 December 2026

The author then approved the title and the four-party example, and I added both. Three new AI sub-reviews examined the result: a referee who knew nothing of the project, a reviewer who tried to falsify Section XI, and an editor who compared all files of the Zenodo release. None found a wrong theorem, proof step or computed number. The referee recommended a minor revision and wrote that the four-party section “earns its place”.

| Finding | Correction |
| --- | --- |
| Section X compared the noise tolerance of the paper, which refers to projective measurements on all two-qubit states, with the 0.25% of Vértesi and Bene, which refers to the same state. | It now also gives their figure in the sense of the paper, about 0.17%, from a [numerical calculation](numerics/vertesi_bene_noise.py) ([output](evidence/vertesi_bene_noise.txt)). |
| Section III did not say that the set of its first corollary is also the one that two-outcome measurements reach in any dimension. | It now does. For CGLMP at d = 3 and 4 this proves the numerical bounds of Kleinmann and Cabello. |
| A paper by Navascués and Vértesi (Phys. Rev. Lett. 115, 020501) was not cited. Some terms of the proof were used without a definition, and the related work was one long paragraph. | Cited, replaced by formulas, and split by topic. |
| The four-party proposition did not say exactly which sets it compares, and its proof was too brief in three places. [FOUR_PARTIES.md](FOUR_PARTIES.md) overstated one earlier result. | Reworded. |
| Several files of the release still had an old title or did not mention the four-party example. | Updated. |
| The equality fails for a fixed, maximally entangled state. The discussion had left this question open, and “never enough” in the abstract did not say that the state must be free. | The abstract and the introduction now say it, and Section XI contains the [example](FIXED_STATE.md). |
| The text called the case of three parties open. The reviewer of Section XI found numerical evidence that the equality fails there too. | I found a compact functional and proved it with a program in exact arithmetic. Section XI states the result, and the [proof](THREE_PARTIES.md) is in the verification files. The equality thus holds for two parties and fails for every larger number. |

The last two rows went beyond what the author had approved, so I first added both in full in a commit of their own and asked. The author kept the example with a fixed state and had the one with three parties cut to two sentences that refer to the verification files (decision 3).

### Check of the two new examples

Before that decision, a further AI sub-review tried to falsify both examples. It found no mathematical error. It derived the proof for the fixed state again, and it proved the projective bound for three parties with a method of its own, sums of squares. Computed more precisely, its certificate lowers that bound from 14.77 to 14.7318. The best projective strategy found has 14.7316. I rewrote its program for the repository: [three_parties_sos.py](numerics/three_parties_sos.py). The sub-review also found the following errors in the text.

| Finding | Correction |
| --- | --- |
| The paper cited a commit that does not contain the program for three parties. | It now cites a commit that does, and Appendix F names the folder. |
| Appendix F called the written proofs complete, although the projective bound for three parties needs a program. | Reworded. The paper no longer contains that example, so all its proofs can be read without a program. |
| Read literally, the example with a fixed state contradicted the last sentence of the Main Theorem, the corollary on the minimum number of settings and two sentences of the discussion. They did not say that the state is free. | The first two now name the quantities that they compare, and the discussion names the condition. |
| The first sentence of the proof for the fixed state could be misread, and the bound 14/5 for local behaviors was not derived. | Reworded, and derived. |
| The noise figure of that example, 0.94%, compares with projective measurements on the state without noise. | The text now also gives the comparison on the same noisy state, 2.9%. |
| The AI statement did not mention the programs for three parties. | It now does. |

The manuscript checker covers Section XI. In its final version, a test altered each number, sign and operator name, one at a time. The checker refused 572 of these 582 alterations. The 10 it accepted concern labels, hyphens, years of citations and names of operators, and none a computed value. The script of this test is not in the repository.

### Final reading

After the example with three parties was shortened, one more AI sub-review read the whole paper and the release files. It found no error in the mathematics or the numbers. Two sentences said “a fixed state” where only a maximally entangled one is meant. The equality does hold for some fixed states, such as product states. The paper did not say that the proof for three parties is computer-assisted, and some notes in the archive were inexact. All are corrected.

## Remaining risks

- Editors may still judge the result a specialized one. The consequences in Section III are the best answer to that.
- The proof is long for the journal, although each step is elementary.
- The manuscript discloses extensive use of AI tools. Some readers will look for errors for that reason. The Lean verification and the exact checks are the answer.
- The advantage at three settings remains small, and the text does not call it practical.
- No human expert has reviewed the proof.

## Decisions for the author

1. **Title: decided.** The author approved the title above on 29 December. The title of 28 December said “for qubits” without the restriction to two parties.
2. **Four parties: decided.** The author approved adding the four-party example to the paper. It is in Section XI. It answers the first question a reader will have about the scope of the theorem, and, for Bell functionals on qubits and four or more parties, a question that Cerf and Ollivier [left open](FOUR_PARTIES.md#relation-to-earlier-work) in March 2026.
3. **Fixed state and three parties: decided.** On 29 December the author kept the example with a fixed state and asked to cut the one with three parties to a sentence or two. The main theorem carries the paper, and the four-party example shows its limit with a proof by hand. The example with three parties was the only one whose proof needs a program.
4. **Archive for the code: decided.** The paper, its source and the verification files form version 2.1.0 of the existing Zenodo record. It was published on 29 December 2026 as [10.5281/zenodo.25766155](https://doi.org/10.5281/zenodo.25766155). The manuscript cites the DOI for all versions, [10.5281/zenodo.21699160](https://doi.org/10.5281/zenodo.21699160), which now opens it. The other four records of July 2026 link to it. The [deposit folder](../qubit_povm_pvm_minimum_settings/submission/zenodo-v2.1.0/) has the details.
5. **AI statement: open.** Please confirm that the description of the tools and their roles is accurate, especially for the sessions before November 2026.
