# Verification files for *Projective measurements suffice for qubit pairs in two-setting Bell experiments*

Alec Kriebel, version 2.1.0. The paper is a separate file of the same Zenodo record, [10.5281/zenodo.21699160](https://doi.org/10.5281/zenodo.21699160).

## Contents

| Folder | Contents |
| --- | --- |
| `qubit_povm_pvm_minimum_settings/artifacts` | Bell coefficients and qubit strategies in exact form, the sum-of-squares certificates, the CGLMP data, exact checks, and the program that proves the two bounds for three parties |
| `qubit_povm_pvm_minimum_settings/bell_lean` | Lean 4 proofs of the two-setting simulation, the three-by-two separation and the minimality, with their checking scripts and earlier reports |
| `qubit_povm_pvm_minimum_settings/paper` | Source of the paper, including the data of its figure |
| `qubit_povm_pvm_minimum_settings/hardening_audit_20261024` | A script that replays the main theorem in an empty Lean kernel environment |
| `qubit_povm_pvm_pra_referee_20261228` | A check that recomputes the two-setting bound, the certificate, the strategies, the CGLMP values, the two examples of Section XI and the figure data printed in the paper from its source, longer versions of the proofs for these examples with exact checks, the proof for three parties (`THREE_PARTIES.md`), and numerical searches and bounds with their output |

`SOURCE.txt` names the repository commit. The proofs, certificates and exact checks are the same as in commit `7f37ca7cd856`, which the paper cites. `SHA256SUMS.txt` lists the checksum of every file.

## Check the files

From this folder, before running anything else:

```sh
shasum -a 256 -c SHA256SUMS.txt
```

## Exact checks

These take less than a minute and need Python 3.10 or later and SymPy 1.14.0, which the commands install in a separate environment.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r qubit_povm_pvm_minimum_settings/requirements.txt
PYTHON="$PWD/.venv/bin/python" sh qubit_povm_pvm_minimum_settings/run_all.sh
.venv/bin/python qubit_povm_pvm_pra_referee_20261228/checks/check_manuscript.py
.venv/bin/python qubit_povm_pvm_pra_referee_20261228/checks/four_parties.py
.venv/bin/python qubit_povm_pvm_pra_referee_20261228/checks/fixed_state.py
```

## Lean proofs

These need Git, the environment from the previous section and [elan](https://github.com/leanprover/elan), which installs the pinned Lean 4.19.0. The `run_lean.py` command downloads the pinned Mathlib with its prebuilt files, which takes several gigabytes. It compiles every module of the project, checks the statements in `validation`, and lists the axioms behind every public theorem.

```sh
cd qubit_povm_pvm_minimum_settings/bell_lean
../../.venv/bin/python -m pip install -r requirements-preflight.txt
../../.venv/bin/python scripts/run_lean.py --bootstrap --serial
../../.venv/bin/python ../hardening_audit_20261024/run_replay.py --root .
```

[CERTIFIED_COVERAGE.md](qubit_povm_pvm_minimum_settings/bell_lean/docs/CERTIFIED_COVERAGE.md) matches each claim of the paper to its theorem and names the parts that are proved only in the text. Lean does not cover Section III of the paper (the general two-setting bound, the CGLMP values and the Schmidt-number statement), the noise tolerance or Section XI. Most scripts in `qubit_povm_pvm_pra_referee_20261228/numerics` also need NumPy, and some SciPy. No proof in the paper depends on them. `three_parties_sos.py` proves the projective bound for three parties a second time, by another method. The others are searches, numerical bounds and enumerations.

Some documents and reports in `bell_lean` describe earlier versions of the paper, whose title was *Minimum Bell-Setting Complexity for Qubit POVM–PVM Separation*, and may link to repository files that are not in this archive.

## License

Text, figures and data use CC BY 4.0. Code and Lean sources, including the scripts in `qubit_povm_pvm_pra_referee_20261228`, use the MIT License. The LaTeX package `lineno.sty` in the folder of the paper is by other authors and uses the LaTeX Project Public License. See `qubit_povm_pvm_minimum_settings/LICENSE`.
