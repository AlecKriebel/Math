# The two-setting equality fails for four parties

**Statement.** Let four parties hold one qubit each and choose between two measurements. With shared randomness, the behaviors of generalized measurements then form a strictly larger set than those of projective measurements. One measurement with three outcomes is enough to leave the projective set. The two-setting equality of the paper therefore holds for two parties and fails for four. It also fails for more than four, because the other parties can be ignored. It already fails for [three parties](THREE_PARTIES.md), but one step of that proof needs a computer.

An AI sub-review found this example on 28 December 2026 while testing the scope of the paper's title. Claude Opus 5.6 checked every step of the proof, further AI sub-reviews derived it again, and [four_parties.py](checks/four_parties.py) checks the values and the operator identities exactly. The example has not been peer reviewed.

## The two functionals

Call the parties A, B, C and D. All measurements have outcomes ±1 and observables A₀, B₀, B₁, C₀, C₁, D₀, D₁, except the second measurement of A, which has three outcomes with effects M₀, M₁, M₂. Let φₐ = 2πa/3 and

- Z′ = (D₀ + D₁)/√2 and X′ = (D₀ − D₁)/√2,
- T = √2 ⟨B₀C₀Z′ + A₀C₁X′⟩,
- S = Σₐ ⟨Mₐ (cos φₐ B₀C₀ + sin φₐ B₁C₀X′)⟩.

Both are linear in the probabilities of the behavior.

## A generalized measurement reaches T = 2√2 and S = 1

Take A₀ = B₀ = C₀ = Z, B₁ = C₁ = X, D₀ = (Z + X)/√2, D₁ = (Z − X)/√2 and Mₐ = (1 + cos φₐ X + sin φₐ Y)/3. The state is the common +1 eigenvector of the four commuting, independent operators

Z_A X_C X_D, Z_B Z_C Z_D, X_A Z_B Z_C and Y_A X_B Z_C X_D.

Here Z′ = Z and X′ = X, so the first two operators give T = 2√2. The last two give S = Σₐ (cos² φₐ + sin² φₐ)/3 = 1.

## Projective strategies with T = 2√2 have S ≤ √3/2

Since

2√2 − √2 (B₀C₀Z′ + A₀C₁X′) = [(B₀C₀ − Z′)² + (A₀C₁ − X′)²]/√2 ≥ 0,

every projective strategy has T ≤ 2√2, and a mixture reaches 2√2 only if all its members do. So consider one projective strategy with T = 2√2, and by a further mixture a pure state ψ. The identity gives

B₀C₀ψ = Z′ψ and A₀C₁ψ = X′ψ.  (1)

1. **D₀ and D₁ anticommute.** Applying (1) twice gives Z′²ψ = ψ, and Z′² = 1 + (D₀D₁ + D₁D₀)/2. Hence (D₀D₁ + D₁D₀)ψ = 0. On a qubit this anticommutator is a multiple of the identity if both observables are nontrivial, and invertible if one of them is ±1. So it vanishes, and Z′² = X′² = 1.
2. **C₀ and C₁ anticommute.** By (1), (C₀C₁ + C₁C₀)A₀B₀ψ = (X′Z′ + Z′X′)ψ = 0. The same argument applies.
3. **Only part of Mₐ contributes.** By (1), A₀ψ = Nψ with N = C₁X′ and N² = 1. The operator N anticommutes with K₁ = B₀C₀ and with K₂ = B₁C₀X′. For K = K₁ or K₂ this gives ⟨A₀MₐA₀ K⟩ = ⟨Mₐ NKN⟩ = −⟨MₐK⟩. So Mₐ can be replaced by (Mₐ − A₀MₐA₀)/2, the part that changes sign under conjugation by A₀.
4. **The same for B₁.** By (1), B₀ψ = C₀Z′ψ, and conjugation by C₀Z′ changes the sign of C₀X′. So B₁ can be replaced in K₂ by B̃ = (B₁ − B₀B₁B₀)/2, which anticommutes with B₀ and satisfies B̃² ≤ 1.
5. **The bound.** A projective qubit measurement has at most two nonzero effects. If one of them is the identity, step 3 gives S = 0. Otherwise they are M_a = P and M_b = 1 − P with a rank-one projector P, and their parts from step 3 are Q and −Q with ‖Q‖ ≤ 1/2. Therefore

   S = ⟨Q (αK₁ + βK̃₂)⟩ with K̃₂ = B̃C₀X′, α = cos φ_a − cos φ_b and β = sin φ_a − sin φ_b.

   K₁ and K̃₂ anticommute and their squares are at most 1, so (αK₁ + βK̃₂)² ≤ α² + β² = |e^{iφ_a} − e^{iφ_b}|² = 3. Hence S ≤ √3/2.

A mixture of projective strategies with T = 2√2 thus has S ≤ √3/2 < 1, and the behavior above is not such a mixture. The bound √3/2 is attained by the same state and observables with M₁ = (1 + Y)/2 and M₂ = (1 − Y)/2. ∎

The set of projective behaviors with shared randomness is compact and convex, so some Bell functional has a larger value on the behavior above than on every projective strategy. For example, wT + S has this property for every sufficiently large w. Otherwise a limit of projective behaviors would have T = 2√2 and S ≥ 1. The weight w = 2 is enough: projective strategies reach at most 6.611, and the strategy above reaches 4√2 + 1 ≈ 6.6569. The same then holds for every larger w, because T ≤ 2√2.

The number 6.611 is a [numerical upper bound](numerics/four_parties_bound.py) ([output](evidence/four_parties_bound.txt)). Up to local unitaries, only the angle between the two observables of each party matters. Observables ±1 are covered by the angles 0 and π. The script divides the four angles into cells and bounds the largest eigenvalue of the Bell operator on each cell. It uses floating-point arithmetic, so this is not a formal proof, but its margins are far larger than rounding errors. The bound is nearly tight: a separate [search](numerics/four_parties_search.py) found a projective strategy with [6.6102](evidence/four_parties_search.txt).

## Relation to earlier work

Cerf and Ollivier ([arXiv:2603.26875](https://arxiv.org/abs/2603.26875), March 2026) consider any number of parties with two settings each. They ask whether generalized measurements can exceed projective ones at the same local dimension, propose a way to search for a Bell functional that shows it, and leave the question open. For Bell functionals on qubits, the Main Theorem of the paper answers no for two parties, and this example answers yes for four or more. A [further example](THREE_PARTIES.md) answers yes for three. The restriction to Bell functionals amounts to allowing shared randomness. Without shared randomness, the trine example in Section II of the paper already shows a difference for two parties.

Grandjean et al. ([arXiv:1204.3829](https://arxiv.org/abs/1204.3829), 2012) found numerically a small advantage of generalized measurements for three seven-level systems with two settings each. It holds for a fixed Greenberger–Horne–Zeilinger state. Another state of these dimensions violates the same inequality more strongly, so their result does not show an advantage at fixed local dimension.

Searches on 28 and 29 December 2026 found no earlier example for qubits with two settings per party. They covered the web, arXiv, and the titles and, where available, abstracts of more than 350 papers that cite closely related works. They are not a complete review of the literature. The closest results found, besides that of Grandjean et al., are the following.

- Müller-Rigat et al. ([arXiv:2406.12823](https://arxiv.org/abs/2406.12823), 2024) study an inequality for many parties with two settings and three outcomes. The best qubit measurements that they found, in a one-party relaxation, are projective.
- Sarkar, Orthey and Augusiak ([arXiv:2312.04405](https://arxiv.org/abs/2312.04405), 2023) certify arbitrary measurements in a star network with independent sources. The outer parties have three settings.

The ingredients of the example are standard: relations that fix the relevant observables on the state, and three states that a three-outcome measurement distinguishes better than any projective one. What appears to be new is that this is possible with two settings per party.

## Consequence for the paper

The Main Theorem concerns two parties and is not affected. For this reason the title says “qubit pairs”, and the abstract, the Main Theorem and the corollary on the minimum number of settings name the two parties. The paper gives this example in Section XI as Proposition 28, where T, S, Z′, X′, α and β are written 𝒯, 𝒮, Z_D, X_D, κ and τ.
