# Exact reproducibility artifacts

This directory contains the exact computational artifacts of the paper: those of
the minimum-setting classification, of the two-setting bounds, and of the
statement on three parties. Numerical searches and conjecture-generation scripts
are deliberately excluded from the proof runner.

## `unit_weight_separation`

This suite checks the \(3\times2\) separation stated in the current manuscript:
the rational Bell functional whose CHSH term has weight one, both qubit-POVM
strategies, the sum-of-squares certificate that bounds every projective qubit
strategy by \(173/50\), and the white-noise threshold.

## `two_setting_bounds`

This suite checks the applications of the two-setting theorem to the CGLMP
expressions: the residue form against the original definition, the local and
relabeled-box maxima, and the qubit strategies that attain the bound. It also
prints the values for the figure of the manuscript. The manuscript checker of the
December referee pass computes them again and compares them with the figure. The proof for every number of
outcomes is in the manuscript; the enumerations here are finite.

## `three_parties`

This program proves the two bounds for three parties that Section XI of the
manuscript quotes: a strategy with a three-outcome measurement exceeds 14.79, and
no projective strategy reaches 14.77. Unlike the other suites it is part of a
proof, which the manuscript does not contain.
[THREE_PARTIES.md](../../qubit_povm_pvm_pra_referee_20261228/THREE_PARTIES.md)
gives it in full and explains why finitely many matrices are enough.

## `three_by_two_separation`

Earlier manuscript versions used the same functional with CHSH weight ten. This
suite checks the explicit rational \(3\times2\) Bell functional, the
simple and strengthened algebraic qubit-POVM strategies, and the finite
algebraic identities used in the global fixed-qubit PVM upper bound.

The verifier reads its coefficient and strategy files relative to its own
location, so it does not depend on the caller's working directory.

## `two_by_two_closure`

This suite checks the exact algebraic identities used by the residual
\((2,3)\)-by-\((2,3)\) closure proof. It also includes a rational constructive
simulator for the rank-zero stratum and a machine-readable summary of the
central formulas.

The symbolic verifier is a certificate/regression layer for the algebraic
identities. The universal convexity, duality, architecture-reduction, and
rank-stratification arguments remain human-readable proofs in the manuscript.

## Running

From the publication directory:

```sh
./run_all.sh
```

The runner uses the repository's adjacent `.venv` when present, otherwise
`python3`. Set `PYTHON=/path/to/python` to override that selection.

The runner:

1. checks Python and the pinned SymPy version;
2. verifies every exact source artifact against `SHA256SUMS.txt`;
3. runs the exact \(3\times2\) separation verifiers for both weights;
4. runs the exact \(2\times2\) closure verifier;
5. runs the rank-zero rational simulator;
6. runs the CGLMP and relabeling checks;
7. proves the two bounds for three parties.

It performs no dependency installation and makes no network requests.
