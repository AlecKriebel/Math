# Referee log, 28 and 29 December 2026

Times in UTC. Percentages estimate progress toward a manuscript ready to submit to Physical Review A.

| Time | Completion | Checkpoint |
| --- | ---: | --- |
| 21:16 | 10% | Started from commit `c5f71117`. Derived every proof again by hand and reran the certificates. Found no mathematical error. Judged the main weakness to be significance and presentation. |
| 21:25 | 30% | Derived the two-outcome structure, the general bound L + (√2 − 1)(R − L) and the exact CGLMP value for every d from the main theorem, and confirmed each ingredient in exact arithmetic. My first guess for the CGLMP value, 2√2 for every d, was wrong; numerical search gave 2.6213 at d = 3 and led to the correct formula. |
| 21:31 | 45% | Rewrote the manuscript in two-column REVTeX format, from 33 to 19 pages. |
| 21:34 | 55% | The prior-art review found that Moroder et al. (2013) had already bounded the d = 3 value numerically for general measurements. Changed the claim from settling an open value to giving an analytic proof and extending it to all d. |
| 21:44 | 70% | Acted on the cold referee's report: added the literature on binary correlations, and replaced the CHSH weight ten by one, which raises the certified noise tolerance to 0.55%. Proved the new separation in Lean. The falsification review found no wrong theorem or number; its text corrections are included. |
| 21:51 | 80% | Installed the revision, the new exact checks and three Lean modules. The full Lean project and the contract files compile. The build of the line-numbered copy exposed a fault in the figure, now fixed. |
| 21:58 | 90% | Rewrote the cover letter and submission notes, archived the searches, and wrote the referee report. |
| 22:26 | 97% | Continuous integration passed on commit `5726159d` ([run 52394630291](https://github.com/AlecKriebel/Math/actions/runs/52394630291)): exact suite, both PDFs, a byte-identical upload archive, all Lean modules and contracts from source, the axiom audit, and the kernel replay of the main equality. The author decisions in the referee report remain. |
| 23:19 | 98% | The author chose the title *Projective measurements suffice for qubits in two-setting Bell experiments* and asked for one Zenodo record in place of the five of July 2026. Changed the title and the data citation, and prepared version 2.1.0 of record 21699161 for publication after the pull request is merged. The deposit tool can now add a version to an existing record. |
| 05:14 (29 December) | 98% | After the merge, three new AI sub-reviews examined the changes. None found a wrong theorem, proof step or number. They found that the title and abstract omitted the restriction to two parties, a false comparison of noise tolerances in the abstract, missing references, and errors in the notes on the Zenodo tool. All are corrected except the title, which the author has to decide. One review found that the equality [fails for four parties](FOUR_PARTIES.md); the proof was checked by hand and exactly by computer. Version 2.1.0 is not yet published on Zenodo. |

No outside individual was contacted. No GitHub or Zenodo release was made.
