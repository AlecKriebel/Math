# Verification files for *Projective measurements suffice for qubits in two-setting Bell experiments*

Alec Kriebel, version 2.1.0. The paper is a separate file of the same Zenodo record, [10.5281/zenodo.21699160](https://doi.org/10.5281/zenodo.21699160).

## Contents

| Folder | Contents |
| --- | --- |
| `qubit_povm_pvm_minimum_settings/artifacts` | Bell coefficients and qubit strategies in exact form, the sum-of-squares certificates, the CGLMP data, and exact checks |
| `qubit_povm_pvm_minimum_settings/bell_lean` | Lean 4 proofs of the two-setting simulation, the three-by-two separation and the minimality, with their checking scripts and earlier reports |
| `qubit_povm_pvm_minimum_settings/paper` | Source of the paper, including the data of its figures |
| `qubit_povm_pvm_minimum_settings/hardening_audit_20261024` | A script that replays the main theorem in an empty Lean kernel environment |
| `qubit_povm_pvm_pra_referee_20261228` | A check that recomputes the formulas, certificate, strategies, CGLMP values and figure data printed in the paper from its source, and numerical searches with their output |

`SOURCE.txt` names the repository commit. The proofs, certificates and exact checks are the same as in commit `94219a37fe09`, which the paper cites. `SHA256SUMS.txt` lists the checksum of every file.

## Check the files

From this folder, before running anything else:

```sh
shasum -a 256 -c SHA256SUMS.txt
```

## Exact checks

These take less than a minute and need Python 3 and SymPy 1.14.0, which the commands install in a separate environment.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r qubit_povm_pvm_minimum_settings/requirements.txt
PYTHON=python sh qubit_povm_pvm_minimum_settings/run_all.sh
python qubit_povm_pvm_pra_referee_20261228/checks/check_manuscript.py
```

## Lean proofs

These need Git, Python 3 and [elan](https://github.com/leanprover/elan), which installs the pinned Lean 4.19.0. Use the environment from the previous section. The `run_lean.py` command downloads the pinned Mathlib with its prebuilt files, which takes several gigabytes. It compiles every module of the project, checks the statements in `validation`, and lists the axioms behind every public theorem.

```sh
cd qubit_povm_pvm_minimum_settings/bell_lean
python -m pip install -r requirements-preflight.txt
python scripts/run_lean.py --bootstrap --serial
python ../hardening_audit_20261024/run_replay.py --root .
```

[CERTIFIED_COVERAGE.md](qubit_povm_pvm_minimum_settings/bell_lean/docs/CERTIFIED_COVERAGE.md) matches each claim of the paper to its theorem and names the parts that are proved only in the text. Lean does not cover Section III of the paper (the general two-setting bound, the CGLMP values and the Schmidt-number statement) or the noise tolerance. The numerical searches in `qubit_povm_pvm_pra_referee_20261228/numerics` also need NumPy and SciPy. They are supporting evidence and not part of any proof.

Some documents and reports in `bell_lean` describe earlier versions of the paper, whose title was *Minimum Bell-Setting Complexity for Qubit POVM–PVM Separation*, and may link to repository files that are not in this archive.

## License

Text, figures and data use CC BY 4.0. Code and Lean sources use the MIT License. See `qubit_povm_pvm_minimum_settings/LICENSE`.
