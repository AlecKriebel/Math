# Checks

The proofs in the paper do not depend on these programs. They test the
formulas and the dimension counts independently.

| Program | What it tests |
| --- | --- |
| `check_symbolic.py` | The local identities of Sections 3 and 4, for undetermined functions |
| `check_ball_jets.py` | Section 3: the equation `d(delta) = 0` at a point, order by order, for random polynomials `R`; expected: only the three known forms survive |
| `check_elliptic_numeric.py` | Theorem 1.3: number of solutions of (4.4) over the Riemann sphere for chi(O_M) = 1 to 5; expected 2 p_g |

Each program takes a few seconds. The second one uses exact arithmetic modulo a
prime. The third one counts the singular values that tend to zero under
refinement and checks that the next one stays away from zero. This is numerical
evidence, not a rigorous enclosure.

```bash
python3 -m pip install -r requirements.txt
```

```bash
python3 check_symbolic.py && python3 check_ball_jets.py && python3 check_elliptic_numeric.py
```

Every program exits with an error if a check fails. `expected_output.txt`
contains the output of a run with Python 3.11.
