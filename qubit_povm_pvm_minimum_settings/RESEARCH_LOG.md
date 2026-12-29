# Research log

## 2026-07-29 20:14 PDT — publication production started

- Began a dependency-complete publication package for the fixed-qubit
  POVM-versus-PVM minimum-setting theorem.
- Frozen mathematical sources:
  - Phase-I separation and reduction artifacts supplied in the research
    staging archive and copied into this package where proof-critical;
  - residual closure release in commit `49c75ca5d658f030f8b8d3af640254e2d0913df6`.
- Governing editorial decisions:
  - state equality only for shared-randomness-convexified behavior sets;
  - do not claim equality of individual POVMs and PVMs;
  - do not claim either exact global optimum for the displayed `3 x 2`
    Bell functional;
  - omit the proposed private-randomness entropy corollary unless an
    adversarial extension is proved separately;
  - use conservative priority language and no unverified “first” claim;
  - keep numerical discovery code outside the exact proof path.
- Started parallel proof, reproducibility, and literature audits.

## 2026-07-29 20:29 PDT — theorem and verifier audits closed

- Consolidated the exact \(3\times2\) separation, one-binary-party theorem,
  residual-architecture reduction, and Lorentz-incidence closure into one
  self-contained manuscript.
- The adversarial proof audit found no unresolved load-bearing mathematical
  dependency. Publication-facing repairs were incorporated for zero effects,
  deterministic postprocessing, incidence-manifold dimension, tangent
  integration, multiplier signs, and exceptional fibers.
- Built an offline verification suite with byte-checked source artifacts and
  a pinned SymPy version. A clean run from outside the repository passed the
  separation, closure, and rank-zero checks in 7.28 seconds.
- Preserved the distinction between exact certificates and human proof:
  executable checks cover encoded identities and constructions, not the
  complete quantified convex-geometric argument.

## 2026-07-29 20:43 PDT — publication candidate frozen

- Completed a current primary-source priority and Bell-equivalence audit.
  The \(3\times2\) qualitative phenomenon is prior art; the defensible
  contribution is the arbitrary-output \(2\times2\) closure, the resulting
  minimum-input classification, and the exact rational certificate.
- Added a 22-entry audited BibTeX database and manuscript citations for the
  closest separation, simulability, dichotomic-reduction, finite-dimension,
  and zero-effect-corrigendum literature.
- A final manuscript-specific proof pass found one overbroad smoothness
  statement and four smaller definition/boundary issues. All were repaired,
  and the recheck passed.
- Compiled a 24-page warning-free PDF. Rendered and inspected every page;
  repaired the threshold and rank-trichotomy figures and checked all figures
  in grayscale.
- Built and clean-compiled `submission/arxiv_source.tar.gz`.
- Overall release assessment: **READY, NEEDS EXPERT SCRUTINY**. No independent
  expert human review or journal/arXiv submission has yet occurred.

## 2026-07-29 22:08 PDT — referee revision verified

- Completed the requested referee-facing expansion while preserving the
  theorem's exact scope: equality is asserted only for
  shared-randomness-convexified two-input behavior sets, not for raw strategy
  images or same-state simulations.
- Added the page-one Main Theorem, explicit proof bridges for the
  one-binary-party reduction, residual architecture, Lorentz incidence
  reconstruction, determinant multipliers, second variation, projective
  fibers, and rank-zero simulation, together with a theorem-to-artifact map.
- Updated the literature discussion and retained only qualified novelty
  language. The earlier \(3\times2\) phenomenon is identified as prior art.
- Revised the AI-use disclosure to state substantive use across the research
  workflow, the human-directed scope, author responsibility, independent
  checkability, and the absence of prior independent expert verification.
- Re-ran all exact checks under Python 3.14.6 and SymPy 1.14.0: eight artifact
  hashes, the exact separation certificate, all 39 closure checks, and the
  rank-zero simulator passed.
- Built warning-free 34-page publication and line-numbered review PDFs.
  Every publication page was rendered and inspected; representative first,
  middle, and final review pages confirmed clear continuous line numbering.
- Regenerated and clean-compiled the standalone arXiv source archive to the
  same 34-page manuscript.

## 2026-09-11T02:35:33.819693+00:00 — complete local Lean verification (goal completion: 100%)

Repaired the cloud Lean draft in `bell_lean/` and completed fresh pinned Lean 4.19.0 run `20260911T022153Z-2ea5f99b`: 58 production modules plus the umbrella, 25 expanded statement contracts, and 675 public theorem dependency audits passed. Only standard Lean axioms occur; no admitted proof or custom mathematical axiom was introduced. All main endpoints, finite complete-strategy simulation, 3×2 minimum-setting separation and strengthened Appendix B attainment are checked. The existing exact artifact suite also passed.

Independent adversarial reviews checked the mathematical interfaces, rank cases, manuscript correspondence, proof-dependency architecture and all final receipt/log/source hashes. See `bell_lean/CERTIFICATION.md` and its claim-to-theorem map for precise scope, repairs, trust assumptions and reproducibility. Main theorem hypotheses were retained; one intermediate permutation helper required its intended partition-preservation hypothesis. No outside individual was contacted, and no new GitHub/Zenodo release was created.

## 2026-09-12T04:17:26.963202+00:00 — Lean referee response (completion: 100%)

Corrected Definition 5.1: Lorentz signature is a separate requirement, not implied by positive ray pairings. Independent exact counterexample review and Lean probe confirm the issue; the existing physical Lean proof retains its invertible Gram-frame hypothesis and requires no repair. Clarified auxiliary coverage limits and fixed certificate evidence links to its original immutable run. Rechecked unchanged certified proof fingerprints, reran the independent matrix contract and exact artifact suite, and rebuilt/inspected both paper PDFs and the active source submission archive. Details: `referee_response_20260911/RESPONSE.md`.

## 2026-11-22 — PRA submission revision

- 19:10 UTC (25% of the revision). Used the adversarial review to prioritize the two-setting equality, its operational scope, the proof defects, and the reproducibility of the upload files.
- 19:14 UTC (80%). Replaced the projective-fiber case calculation with a frame-rank proof, gave the singlet/trine counterexample to raw equality, and treated commuting, scalar and empty-alphabet cases explicitly. Added the two-angle Bell optimization and finite-dimensional Schmidt-number corollaries. Included the exact rational SOS matrix that bounds the projective score by 28.9. An independent check matched all 144 entries and all twelve pivots, reduced the full noncommutative identity, and checked the other support cases and the claimed gap.
- 19:18 UTC (100% of the proposed revision). Hardened the exact checkers and verified that the altered inputs and optimized-Python runs fail. The symbolic and physical input suites passed. Compared both 33-page PDF layouts and the standalone TeX archive with clean builds and verified the revised figure in each PDF. The new manuscript identifies the scope of the unchanged Lean proofs and cites the November source-build and kernel-replay evidence. The exact software versions used in earlier AI-assisted research were unavailable in the retained project records. Prepared these edits for review on a dedicated PR branch.


## 2026-11-22 — independent referee pass before PRA submission

- 21:38 UTC (15% of the referee pass). A second AI reviewer, Claude Fable 5.2, read the revised manuscript in full and checked each proof step by hand. No stated result was found to be wrong.
- 21:57 UTC (60%). Independent sub-reviews audited the Lean statements against the paper's claims and every bibliography entry against Crossref and arXiv. The statements match. The introduction now records that Navascués et al. state the two-setting CGLMP case as a conjecture, that Cerf and Ollivier propose two-setting functionals as a route to a POVM advantage, and that Zhu et al. leave that program open. Nine verified references were added and the description of Cerf and Ollivier was corrected.
- 22:04 UTC (80%). An adversarial reading found that stationarity of the maximizer and the second derivative along curved feasible curves were asserted without derivation. Both derivations are now in Sections 7 and 8. Smaller imprecisions in the reductions, the rank-zero case and the verification appendix were repaired.
- 22:32 UTC (92%). An independent numerical attack reproduced the sum-of-squares identity exactly, found no projective value above 28.8877 for the three-setting functional, and found no POVM-over-PVM gap in 7,845 two-setting functionals. The search detects the known three-setting advantage, so it is a meaningful control.
- Remaining before submission (author decisions): name the AI tools used in the earlier research stages in the disclosure, and consider a DOI-bearing archive for the verification software. The [referee report](../qubit_povm_pvm_pra_referee_20261122/REFEREE_REPORT.md) lists the checks, changes and residual risks. No outside individual was contacted.


## 2026-12-28 — third referee pass before PRA submission

- 21:16 to 21:58 UTC (90% of the pass). Claude Opus 5.6 derived every proof again and found no error in a stated result. The changes concern significance, literature and presentation.
- New consequences of the two-setting equality: an explicit qubit bound for every two-setting functional and the exact CGLMP qubit maximum 2 + (√2 − 1)d/(d − 1). Added Moroder et al. (2013), who had bounded the d = 3 value numerically, and the literature on binary correlations.
- The three-by-two functional now has CHSH weight one. It has a new integer certificate for the bound 173/50, POVM values 2√2 + 16/25 and (16 + 2√1258)/25, a certified white-noise tolerance of 0.55%, and a Lean proof in three new modules. The weight-ten artifacts remain for the earlier versions.
- The manuscript is now 18 two-column pages. Author decisions remaining: the title, a DOI-bearing archive for the code, and confirmation of the AI statement. The [referee report](../qubit_povm_pvm_pra_referee_20261228/REFEREE_REPORT.md) lists the checks and changes. No outside individual was contacted and no release was made.
- 23:19 UTC (98%). The author chose the title *Projective measurements suffice for qubits in two-setting Bell experiments*. The five Zenodo records of July 2026 cannot be merged, so [version 2.1.0](submission/zenodo-v2.1.0/README.md) of record 21699161 will hold the paper, its source and the verification files together. The manuscript cites that record's DOI for all versions, 10.5281/zenodo.21699160. Publication waits for the pull request to be merged.
- 2026-12-29, 05:14 UTC (98%). Three new AI sub-reviews examined the merged changes and found no wrong theorem, proof step or number. The abstract now names two parties and no longer claims a larger noise tolerance than all earlier functionals. New finding: the two-setting equality [fails for four parties](../qubit_povm_pvm_pra_referee_20261228/FOUR_PARTIES.md), with an exact proof; three parties remain open. The title omits the restriction to two parties, so its wording and the publication of version 2.1.0 wait for the author. The [referee report](../qubit_povm_pvm_pra_referee_20261228/REFEREE_REPORT.md) lists all corrections.
- 2026-12-29, 06:05 UTC (98%). Two further AI sub-reviews examined these corrections and found no error in the mathematics. Section III now names two settings where one sentence did not, the wording on two earlier papers is exact, and the discussion cites the numerical search of Grandjean et al. (2012) for three parties. The manuscript checker now also covers the trine example and the whole two-setting bound. Continuous integration passed on commit `d68c5ca1`, before these last changes. The title and the publication of version 2.1.0 still wait for the author.
- 2026-12-29, 06:50 UTC (98%). Continuous integration passed on commit `24798618`. A further AI sub-review of the last corrections found no error in the mathematics. The discussion now states that for Bell functionals on qubits the equality holds for two parties, fails for four or more, and is open for three, and it refers to the four-party proof in the verification files. The discrimination operators in Section X are now called ω, because J is the metric in Section VII. The manuscript checker now also reads the relation signs, numbers of settings and ranges in the main statements. The title and the publication of version 2.1.0 still wait for the author.
- 2026-12-29, 16:20 UTC (98%). The author approved the title *Projective measurements suffice for qubit pairs in two-setting Bell experiments* and the four-party example, which is now Section XI. Three further AI sub-reviews found no wrong theorem, proof step or number. The [referee report](../qubit_povm_pvm_pra_referee_20261228/REFEREE_REPORT.md) lists the corrections. Version 2.1.0 is not yet published on Zenodo.
- 2026-12-29, 16:53 UTC (98%). The two-setting equality also [fails for three parties](../qubit_povm_pvm_pra_referee_20261228/THREE_PARTIES.md), proved in exact arithmetic by two programs with different methods, and hence for every number of parties above two. It also [fails for a fixed, maximally entangled state](../qubit_povm_pvm_pra_referee_20261228/FIXED_STATE.md), with a proof by hand. Both examples are in Section XI, and a further AI sub-review found no mathematical error in them. The author decides whether they stay in the paper before version 2.1.0 is published on Zenodo.
- 2026-12-29, 18:04 UTC (98%). The author kept the example with a fixed state in the paper and had the one with three parties cut to two sentences that refer to its [proof](../qubit_povm_pvm_pra_referee_20261228/THREE_PARTIES.md) in the verification files. All proofs in the paper can now be read without a program. The author also asked for the publication of version 2.1.0 on Zenodo. One more AI sub-review of the paper and the release files found no error in the mathematics or the numbers, and its corrections to the wording are applied.
- 2026-12-29, 19:02 UTC (98%). Version 2.1.0 is published on Zenodo as [10.5281/zenodo.25766155](https://doi.org/10.5281/zenodo.25766155), from commit `7fcfd256`, on which continuous integration passed ([run 52585458391](https://github.com/AlecKriebel/Math/actions/runs/52585458391)). The DOI for all versions, [10.5281/zenodo.21699160](https://doi.org/10.5281/zenodo.21699160), now opens it. The complete Lean project is in the record. By 19:11 UTC the four other records of July 2026 linked to it. No GitHub release was made.
- 2026-12-29, 19:32 UTC (98%). At the author's request, the [page of the paper](https://aleckriebel.com/research/minimum-bell-setting-complexity/), the list of papers on aleckriebel.com and the [list on GitHub Pages](https://aleckriebel.github.io/Math/) now show version 2.1.0 with its new title, results and DOI. The address of the page is unchanged, and the PDF of version 1.1.0 stays there for existing links.
- 2026-12-29, 19:50 UTC (99%). At the author's request, the manuscript for *Physical Review A* received two sentences on earlier work. Section X now says that its functional follows the construction of Vértesi and Bene, and the Discussion says that Remark 4 answers the question of Cerf and Ollivier for behaviors without shared randomness. No result, number or proof changed. The PDFs and the TeX archive were rebuilt, the exact checks and the manuscript checker pass, and a search of recent arXiv papers found no competing result. The [text for the submission form](submission/pra_form.md) is ready. Version 2.1.0 on Zenodo is unchanged.
- 2026-12-29, 20:13 UTC (99%). The AI use disclosure was compared with the policy of APS and made more specific. It now gives the model versions found in the local session records, names the review of the first version by Claude Fable 5 as recalled by the author, and says that the author had the results checked with these tools. The caption of Fig. 1 says that the code that computes and plots the values was written with an AI tool. No result, number or proof changed. The PDFs, the TeX archive, the [text for the submission form](submission/pra_form.md) and the cover letter are updated, and the exact checks and the manuscript checker pass. The submission form of *Physical Review A* is filled in up to the article information.
- 2026-12-29, 20:20 UTC (100% of the submission). The author submitted the manuscript to *Physical Review A* as a Regular Article in the section Quantum Information Science. The journal's temporary number is es2026aug11_1091. The submitted file is `paper/main.pdf` of commit `b006194c`, with SHA-256 `31e456292008df293db491271212e11dcc3d035e8343374ca024b86505b073a2`, as confirmed from the copy on the server of APS before the submission. No supplemental files were sent and no referees were suggested. No independent expert has checked the proofs yet, and peer review is the next step.
