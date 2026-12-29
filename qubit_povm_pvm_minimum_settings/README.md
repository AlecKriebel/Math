# Projective measurements suffice for qubit pairs in two-setting Bell experiments

For two inputs per party, every two-qubit POVM behavior with arbitrary finite declared outputs is a finite mixture of complete qubit projective strategies. This gives the exact qubit maximum $2+(\sqrt2-1)d/(d-1)$ of the $d$-outcome CGLMP expression. For three inputs against two, a physical POVM achieves $(16+2\sqrt{1258})/25$ on the paper's rational Bell functional, while every qubit projective strategy scores at most $173/50$. This establishes the minimum input architecture up to party exchange. For four parties with two inputs each, the paper gives a qubit POVM behavior that no mixture of projective qubit strategies reproduces.

## PRA manuscript and files

[Manuscript PDF](paper/main.pdf) · [Line-numbered PDF](paper/review.pdf) · [TeX source archive](submission/arxiv_source.tar.gz) · [Submission metadata](submission/journal_metadata.md)

From this directory, run `bash paper/build.sh --submission` to rebuild the manuscript, line-numbered copy and upload archive. The paper source and bibliography are in [paper/](paper/). The [December referee report](../qubit_povm_pvm_pra_referee_20261228/REFEREE_REPORT.md) records the latest review, the changes it led to, and the remaining author decisions. Two November reviews assess earlier versions: the [pre-submission review](../qubit_povm_pvm_pra_review_20261122/PRA_REVIEW.md) and the [independent referee report](../qubit_povm_pvm_pra_referee_20261122/REFEREE_REPORT.md).

## Verification

- The [exact artifacts](artifacts/) contain the physical strategies, rational Bell coefficients and symbolic checks. With the packages in `requirements.txt` installed, run `bash run_all.sh`. The [manuscript checker](../qubit_povm_pvm_pra_referee_20261228/checks/check_manuscript.py) recomputes the two-setting bound, certificate, strategies, CGLMP values, four-party example and figure data printed in the paper from the TeX source. The functional with CHSH weight ten used in earlier versions remains in `artifacts/three_by_two_separation`, with its own [verifier](../qubit_povm_pvm_pra_review_20261122/check_artifacts.py).
- The [Lean project](bell_lean/) contains the proofs, pinned dependencies, and theorem-to-claim map. From that directory, run `python scripts/run_lean.py --bootstrap --serial` for a source build and axiom audit. The [November verification record](../qubit_povm_pvm_pra_review_20261122/evidence/lean_summary_20261122.json) identifies the expanded physical statement and the dependency replay for the equality and finite-simulation theorems.
- The [formal coverage](bell_lean/docs/CERTIFIED_COVERAGE.md) distinguishes the kernel-checked conclusions from the auxiliary arguments in the manuscript. The machine proof and the manuscript include independent routes to the projective-fiber result.

The [September version 2 package](VERSION_2.md), [earlier referee packet](review_packet/README.md), and [v1.1.0 publication deposit](https://doi.org/10.5281/zenodo.21699161) document earlier versions, which appeared under the title *Minimum Bell-Setting Complexity for Qubit POVM–PVM Separation*. The Zenodo DOI [10.5281/zenodo.21699160](https://doi.org/10.5281/zenodo.21699160) always opens the latest archived version. The September archive's online bootstrap uses the preparatory step described in `VERSION_2.md`.

Alec Kriebel, Independent Researcher. [ORCID 0009-0001-9320-500X](https://orcid.org/0009-0001-9320-500X). The manuscript and data use CC BY 4.0, and the verification code and Lean sources use MIT. [Licenses](LICENSE)
