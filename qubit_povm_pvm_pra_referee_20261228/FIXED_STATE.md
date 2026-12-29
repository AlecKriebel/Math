# The two-setting equality fails for a fixed state

**Statement.** Let two parties share the maximally entangled state Φ⁺ = (|00⟩ + |11⟩)/√2 and randomness, and let each choose between two measurements. The behaviors of generalized measurements on this state then form a strictly larger set than those of projective measurements on the same state. One measurement with three outcomes is enough to leave the projective set. The two-setting equality of the paper therefore needs the freedom to change the state.

An AI sub-review that acted as a referee of the paper found this example on 29 December 2026. Claude Opus 5.6 derived the proof again, and [fixed_state.py](checks/fixed_state.py) checks it exactly. The example has not been peer reviewed.

## The functional

Alice has an observable A₀ with outcomes ±1 and a second measurement with effects M₀, M₁, M₂. Bob has observables B₀ and B₁ with outcomes ±1. Let

F = ⟨A₀(B₀ + B₁) + (M₀ − M₁ − M₂)(B₀ − B₁) + (2/5)(M₁ − M₂)(B₀ + B₁)⟩.

| Strategies | Largest value of F |
| --- | --- |
| Local behaviors | 14/5 = 2.8 |
| Projective measurements on Φ⁺ | 7/√6 ≈ 2.8577 |
| Generalized measurements on Φ⁺ | at least 51√2/25 ≈ 2.8850 |

A [numerical search](numerics/fixed_state_search.py) ([output](evidence/fixed_state_search.txt)) found generalized measurements on Φ⁺ with F = 2.8910, so the strategy below is not the best one. When the state is free, the search reaches 2.892617 with projective and with generalized measurements alike, as the Main Theorem of the paper requires.

## A generalized measurement reaches F = 51√2/25

Take A₀ = Z, B₀ = (Z + X)/√2, B₁ = (Z − X)/√2 and

M₀ = 12(1 + X)/25, M₁ = (13 − 12X + 5Z)/50, M₂ = (13 − 12X − 5Z)/50.

The effects are positive, have rank one, and sum to one. Since B₀ + B₁ = √2 Z, B₀ − B₁ = √2 X, M₀ − M₁ − M₂ = (24X − 1)/25 and M₁ − M₂ = Z/5,

F = √2 (1 + 24/25 + (2/5)(1/5)) = 51√2/25.

## Projective measurements on Φ⁺ have F ≤ 7/√6

F is linear in the behavior, so shared randomness does not raise its maximum, and it is enough to consider one strategy.

1. **A deterministic measurement.** If one of the four measurements always gives the same result, the behavior is local. Fixed outcomes give at most 2 + 4/5 if B₀ = B₁ and at most 2 if B₀ = −B₁, so F ≤ 14/5.
2. **All others.** Otherwise A₀ = a·σ, B_y = b_y·σ, and Alice's second measurement has two nonzero effects (1 ± m·σ)/2, with unit vectors a, b_y and m. On Φ⁺ the means of such observables vanish, and ⟨(a·σ) ⊗ (b·σ)⟩ = a·b′, where b′ is b with the sign of its Y component reversed. Let b₊ and b₋ be the sum and the difference of b₀′ and b₁′. They are orthogonal and have lengths 2 cos χ and 2 sin χ with 0 ≤ χ ≤ π/2.
3. **M₀ = 0.** Then F = a·b₊ ± (2/5) m·b₊ ≤ (14/5) cos χ.
4. **M₁ = 0 or M₂ = 0.** With M₀ = (1 + m·σ)/2,

   F = a·b₊ + m·(b₋ ± b₊/5) ≤ 2 cos χ + 2√(sin² χ + cos² χ/25) ≤ 7/√6.

   The last step is the Cauchy–Schwarz inequality. The bound is attained at cos χ = 25/(14√6). ∎

White noise contributes nothing to F if B₀ and B₁ are traceless. At visibility v the strategy above gives 51√2 v/25, and projective measurements on the same noisy state give at most max(14/5, 7v/√6). The advantage on the noisy state survives up to 2.9% of white noise. Compared with projective measurements on Φ⁺ itself it survives up to 0.94%.

By continuity, generalized measurements also have an advantage on all states close to Φ⁺.

## Relation to earlier work

Gisin's list of open problems ([quant-ph/0702021](https://arxiv.org/abs/quant-ph/0702021), problem 10) says that no Bell inequality was known whose largest violation by some quantum state requires generalized measurements. Vértesi and Bene ([arXiv:1007.2578](https://arxiv.org/abs/1007.2578), 2010) found one for Φ⁺, with three settings for one party and two for the other. This example needs only two for each. That is the smallest number, because with one setting for one party all behaviors are local. One measurement with three outcomes is also the least, because a two-outcome POVM is a mixture of projective measurements.

Web searches on 29 December 2026 found no earlier example with two settings per party. They are not a complete review of the literature.

## Consequence for the paper

The Main Theorem compares the best values over all two-qubit states and is not affected. By that theorem projective measurements reach the value 51√2/25 as well, but only on other states. The paper gives this example in Section XI as Proposition 27, where F is written 𝓕.
