# The two-setting equality fails for three parties

**Statement.** Let three parties hold one qubit each and choose between two measurements. With shared randomness, the behaviors of generalized measurements then form a strictly larger set than those of projective measurements. One measurement with three outcomes is enough to leave the projective set. The same holds for more parties, because the others can be ignored. The two-setting equality of the paper therefore holds for two parties and fails for every larger number.

One of the two bounds behind this statement is proved by a computer. The program [verify_exact.py](../qubit_povm_pvm_minimum_settings/artifacts/three_parties/verify_exact.py) uses only integers and takes a few seconds. A [second program](numerics/three_parties_sos.py) proves a sharper bound by another method. The [example with four parties](FOUR_PARTIES.md) can be checked by hand.

On 29 December 2026 an AI sub-review of the four-party example found numerical evidence that three parties are enough. Claude Opus 5.6 then found the functional below by numerical optimization and a search over small integer coefficients, and wrote the proof. The example has not been peer reviewed.

## The functional

Call the parties A, B and C. All measurements have outcomes ±1 and observables A₀, B₀, B₁, C₀, C₁, except the second measurement of A, which has three outcomes with effects E₀, E₁, E₂. Let E₋ = E₁ − E₂, C₊ = C₀ + C₁, C₋ = C₀ − C₁ and

G = ⟨(A₀B₀ + E₋B₁)(2 − C₊) + (5A₀B₁ − 2E₋B₀)C₋ + 7(E₁ + E₂)C₊ + 2E₀⟩.

| Strategies on three qubits | Largest value of G | Status |
| --- | --- | --- |
| Local behaviors | 14 | exact |
| Projective measurements | at most 14.7318 | proved |
| | 14.7316 | found by a search |
| Generalized measurements | above 14.79 | proved |
| | 14.8127 | found by a search |

The [search](numerics/three_parties_search.py) and its [output](evidence/three_parties_search.txt) are not part of the proof. With its values, the advantage survives up to 0.57% of white noise.

## A generalized measurement reaches G > 14.79

Take A₀ = B₀ = Z, B₁ = X, C₀ = (3Z + 4X)/5, C₁ = (3Z − 4X)/5 and

E₀ = 3(1 + X)/8, E₁ = (5 − 3X + 4Y)/16, E₂ = (5 − 3X − 4Y)/16.

The effects are positive, have rank one, and sum to one. The largest eigenvalue of the Bell operator is 14.7994. The state with the amplitudes

(−34, 28i, 35i, −18, 35, 18i, −34i, −28)/√6978 for |000⟩, |001⟩, …, |111⟩

gives exactly G = 86058/5815 ≈ 14.7993.

## Projective measurements have G < 14.77

G is linear in the behavior, so it is enough to bound the largest eigenvalue of the Bell operator for one strategy.

1. **Normal form.** Two observables of a qubit with eigenvalues ±1 are, up to a unitary, cos θ Z + sin θ X and cos θ Z − sin θ X with 0 ≤ θ ≤ π/2. If one observable of a party is ±1, the Bell operator is block diagonal in an eigenbasis of the other, and each block also occurs for θ = 0 or θ = π/2.
2. **Three cases.** A projective qubit measurement has at most two nonzero effects. For the second measurement of A they are (1 + A₁)/2 and (1 − A₁)/2, for the outcomes 0 and 1, 0 and 2, or 1 and 2.
3. **Convexity.** In each case the Bell operator is affine in each of the three vectors (cos θ, sin θ), one for each party. Its largest eigenvalue is a maximum of expectation values, so it is a convex function of each vector. If a polygon contains the quarter circle on which the vector lies, the largest eigenvalue is at most the largest value at the corners of the polygon.
4. **The corners.** The tangents to the unit circle at the angles 2 arctan(p/20) and 2 arctan(q/20) meet at the rational point ((400 − pq)/(400 + pq), 20(p + q)/(400 + pq)). The 20 points with q = p + 1 and the two ends (1, 0) and (0, 1) are the corners of a polygon that contains the quarter circle.
5. **The computation.** For each case and each of the 22³ combinations of corners the program verifies that 14.77 − (Bell operator) is positive definite. It multiplies the 8 × 8 matrix by its common denominator and checks with integer elimination that all leading principal minors are positive. ∎

These are 31,944 matrices. At the corners the largest eigenvalue is at most 14.7601, so the bound has a margin of 0.0099 there.

## A second proof with a sharper bound

An AI sub-review that tried to falsify this example proved the projective bound again, by sums of squares. In each of the three cases let W₁, …, W₆₄ be the products of 1, A₀, A₁, A₀A₁ with 1, B₀, B₁, B₀B₁ and 1, C₀, C₁, C₀C₁. The program [three_parties_sos.py](numerics/three_parties_sos.py) finds a positive definite rational matrix Q with

β − G = Σᵢⱼ Qᵢⱼ Wᵢ\* Wⱼ,

and then verifies the identity and the positivity with fractions. It obtains β = 14.7318 for the outcomes 0 and 1 or 0 and 2, and 14.6835 for 1 and 2 ([output](evidence/three_parties_sos.txt)). The identity uses only that every observable squares to one and that observables of different parties commute. The bound therefore holds in any dimension if every measurement has at most two nonzero outcomes. The best projective strategy found has G = 14.7316.

## Relation to earlier work

Cerf and Ollivier ([arXiv:2603.26875](https://arxiv.org/abs/2603.26875), March 2026) ask, for any number of parties with two settings each, whether generalized measurements can exceed projective ones at the same local dimension. For Bell functionals on qubits the answer is now known for every number of parties: no for two, by the Main Theorem of the paper, and yes for more. [FOUR_PARTIES.md](FOUR_PARTIES.md#relation-to-earlier-work) lists the closest earlier results and the searches that found no earlier example.

## Consequence for the paper

The Main Theorem concerns two parties and is not affected. Section XI of the paper states the two bounds, 14.79 and 14.77, and refers to this proof.
