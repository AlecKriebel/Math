import Bell.UnitWeightCertificate
import Bell.ProjectiveBound

/-!
# The 3-by-2 separation with a unit-weight CHSH term

The functional is CHSH plus the auxiliary terms of `bellScore`. Compared with
`bellScore`, whose CHSH term has weight ten, it tolerates more noise. The
projective bound 173/50 again quantifies over the actual qubit states and all
declared PVM effects, including zero projections. The physical operator
identities are inherited from `ProjectiveBound` by subtracting nine times the
CHSH operator; only the two operator certificates are new.
-/
noncomputable section
open scoped BigOperators Matrix ComplexOrder
namespace Bell.UnitSOS
open Bell.SOS

/-- The auxiliary pair containing labels 0 and 2. -/
def bell02 (A : AliceObservables) (B : BobObservables) : JointOperator :=
  (7/20 : ℝ) • (1 : JointOperator) + (1 : ℝ) • chsh A B +
  (3/20 : ℝ) • tensor 1 (B 0).matrix +
  (1/5 : ℝ) • tensor 1 (B 1).matrix -
  (1/20 : ℝ) • tensor (A 2).matrix 1 +
  (3/20 : ℝ) • tensor (A 2).matrix (B 0).matrix -
  (1/5 : ℝ) • tensor (A 2).matrix (B 1).matrix

/-- The auxiliary pair containing labels 0 and 1. -/
def bell01 (A : AliceObservables) (B : BobObservables) : JointOperator :=
  (1 : ℝ) • chsh A B +
  (3/10 : ℝ) • ((1 : JointOperator) + tensor (A 2).matrix (B 0).matrix)

theorem bell02_eq (A : AliceObservables) (B : BobObservables) :
    bell02 A B = SOS.bell02 A B - (9 : ℝ) • chsh A B := by
  unfold bell02 SOS.bell02
  module

theorem bell01_eq (A : AliceObservables) (B : BobObservables) :
    bell01 A B = SOS.bell01 A B - (9 : ℝ) • chsh A B := by
  unfold bell01 SOS.bell01
  module

set_option maxHeartbeats 0 in
/-- The independently checked noncommutative coefficient identity. -/
theorem bell02_certificate (A : AliceObservables) (B : BobObservables) :
    (173/50 : ℝ) • (1 : JointOperator) - bell02 A B = gram Q (words A B) := by
  simp only [gram, words_hermitian]
  norm_num [Q, numerator, words, Fin.sum_univ_succ, tensor_mul,
    (A 0).sq_one, (A 1).sq_one, (A 2).sq_one,
    (B 0).sq_one, (B 1).sq_one, bell02, chsh]
  ext i j
  norm_num [Matrix.add_apply, Matrix.sub_apply, Matrix.smul_apply,
    Pi.smul_apply, Complex.real_smul]
  ring

theorem bell02_upper (s : State) (A : AliceObservables) (B : BobObservables) :
    expectation s.density (bell02 A B) ≤ 173/50 :=
  upper_bound_of_gram s (173/50) (bell02 A B) Q L d
    coefficient_factorization (fun k => le_of_lt (pivot_positive k))
    (words A B) (bell02_certificate A B)

set_option maxHeartbeats 0 in
/-- A rational CHSH square identity plus a positive remainder of exactly 11/350. -/
theorem bell01_certificate (A : AliceObservables) (B : BobObservables) :
    (173/50 : ℝ) • (1 : JointOperator) - bell01 A B =
      (5/14 : ℝ) • ((smallSquare0 A B).conjTranspose * smallSquare0 A B) +
      (5/14 : ℝ) • ((smallSquare1 A B).conjTranspose * smallSquare1 A B) +
      (3/20 : ℝ) • ((smallSquare2 A B).conjTranspose * smallSquare2 A B) +
      (11/350 : ℝ) • (1 : JointOperator) := by
  simp only [smallSquare0, smallSquare1, smallSquare2, bell01, chsh,
    Matrix.conjTranspose_add, Matrix.conjTranspose_sub, Matrix.conjTranspose_smul,
    star_trivial, Matrix.conjTranspose_one, tensor_conjTranspose,
    (A 0).hermitian, (A 1).hermitian, (A 2).hermitian,
    (B 0).hermitian, (B 1).hermitian,
    Matrix.add_mul, Matrix.sub_mul, Matrix.mul_add, Matrix.mul_sub,
    Matrix.smul_mul, Matrix.mul_smul, smul_smul,
    tensor_mul, (A 0).sq_one, (A 1).sq_one, (A 2).sq_one,
    (B 0).sq_one, (B 1).sq_one, Matrix.one_mul, Matrix.mul_one,
    tensor_add_left, tensor_add_right, tensor_sub_left, tensor_sub_right, tensor_one_one]
  ext i j
  norm_num [Matrix.add_apply, Matrix.sub_apply, Matrix.smul_apply,
    Pi.smul_apply, Complex.real_smul]
  ring

theorem bell01_upper (s : State) (A : AliceObservables) (B : BobObservables) :
    expectation s.density (bell01 A B) ≤ 173/50 := by
  have h0 := state_expectation_square_nonneg s (smallSquare0 A B)
  have h1 := state_expectation_square_nonneg s (smallSquare1 A B)
  have h2 := state_expectation_square_nonneg s (smallSquare2 A B)
  have hi := congrArg (expectation s.density) (bell01_certificate A B)
  simp only [map_sub, map_add, map_smul, state_expectation_one, smul_eq_mul, mul_one] at hi
  linarith

end Bell.UnitSOS

namespace Bell

/-- The CHSH combination of the signed correlators of `bellScore`. -/
def chshScore (p : Behavior separatorArchitecture) : ℝ :=
  correlation p 0 0 + correlation p 0 1 + correlation p 1 0 - correlation p 1 1

/-- CHSH plus the three auxiliary probabilities. -/
def unitBellScore (p : Behavior separatorArchitecture) : ℝ :=
  chshScore p + (3/5) * p 2 0 0 0 + (3/5) * p 2 0 1 1 + (4/5) * p 2 1 2 0

/-- `10 C + T = 10 (C + T) - 9 T`, stated as `C + T = (10 C + T) - 9 C`. -/
theorem unitBellScore_eq (p : Behavior separatorArchitecture) :
    unitBellScore p = bellScore p - 9 * chshScore p := by
  unfold unitBellScore bellScore chshScore
  ring

theorem chshScore_add (p q : Behavior separatorArchitecture) :
    chshScore (p+q) = chshScore p + chshScore q := by
  unfold chshScore correlation
  norm_num [Fin.sum_univ_succ, aliceSign, bobSign, Pi.add_apply]
  <;> norm_num only [Fin.ext_iff, Fin.coe_ofNat_eq_mod]
  <;> simp only [ite_true, ite_false]
  <;> ring

theorem chshScore_smul (r : ℝ) (p : Behavior separatorArchitecture) :
    chshScore (r • p) = r * chshScore p := by
  unfold chshScore correlation
  norm_num [Fin.sum_univ_succ, aliceSign, bobSign, Pi.smul_apply, smul_eq_mul]
  <;> norm_num only [Fin.ext_iff, Fin.coe_ofNat_eq_mod]
  <;> simp only [ite_true, ite_false]
  <;> ring

def unitBellLinear : Behavior separatorArchitecture →ₗ[ℝ] ℝ where
  toFun := unitBellScore
  map_add' p q := by
    simp only [unitBellScore_eq, bellScore_add, chshScore_add]
    ring
  map_smul' r p := by
    simp only [unitBellScore_eq, bellScore_smul, chshScore_smul, RingHom.id_apply, smul_eq_mul]
    ring

theorem physical_chsh_expectation (s : ProjectiveStrategy separatorArchitecture) (k : Fin 3) :
    chshScore s.toStrategy.behavior =
      expectation s.state.density (SOS.chsh (projectiveAlice s k) (projectiveBob s)) := by
  simp only [chshScore, projective_correlation, SOS.chsh, projectiveAlice, projectiveBob,
    tensor_add_right, tensor_sub_right, map_add, map_sub,
    Matrix.cons_val_zero, Matrix.cons_val_one]
  ring

theorem unit_expectation (s : ProjectiveStrategy separatorArchitecture) (k : Fin 3) :
    unitBellScore s.toStrategy.behavior = expectation s.state.density
      (physicalBellOperator s - (9 : ℝ) • SOS.chsh (projectiveAlice s k) (projectiveBob s)) := by
  rw [unitBellScore_eq, physical_bell_expectation, physical_chsh_expectation s k,
    map_sub, map_smul, smul_eq_mul]

/-- The physical upper bound, with every ternary support and degeneracy covered. -/
theorem projective_strategy_unit_upper (s : ProjectiveStrategy separatorArchitecture) :
    unitBellScore s.toStrategy.behavior ≤ 173/50 := by
  rcases ternary_pvm_has_zero (s.alice 2) with h0 | h1 | h2
  · rw [unit_expectation s 1, physical_bell_zero0 s h0, ← SOS.chsh_switch,
      ← UnitSOS.bell02_eq]
    exact UnitSOS.bell02_upper s.state _ _
  · rw [unit_expectation s 0, physical_bell_zero1 s h1, ← UnitSOS.bell02_eq]
    exact UnitSOS.bell02_upper s.state _ _
  · rw [unit_expectation s 0, physical_bell_zero2 s h2, ← UnitSOS.bell01_eq]
    exact UnitSOS.bell01_upper s.state _ _

theorem raw_projective_unit_upper :
    ∀ p ∈ rawPVM separatorArchitecture, unitBellScore p ≤ 173/50 := by
  rintro p ⟨s, rfl⟩
  exact projective_strategy_unit_upper s

/-- The projective bound for every shared-randomness mixture. -/
theorem convex_projective_unit_upper :
    ∀ p ∈ convexPVM separatorArchitecture, unitBellScore p ≤ 173/50 :=
  linear_bound_on_convexHull unitBellLinear (rawPVM separatorArchitecture) (173/50)
    raw_projective_unit_upper

/-- The value attained by the maximally entangled state and the ternary POVM. -/
theorem unit_witness_value :
    unitBellScore witnessBehavior = 2 * Real.sqrt 2 + 16/25 := by
  rcases witness_correlations with ⟨h₀₀, h₀₁, h₁₀, h₁₁⟩
  rw [unitBellScore_eq, witness_value]
  unfold chshScore lower
  rw [h₀₀, h₀₁, h₁₀, h₁₁]
  unfold halfRoot
  ring

theorem unit_bound_lt_witness : (173/50 : ℝ) < 2 * Real.sqrt 2 + 16/25 := by
  nlinarith [sqrtTwo_rational_lower]

/-- The unit-weight functional separates the convex hulls at three-by-two inputs. -/
theorem three_by_two_unit_separation : StrictSeparation separatorArchitecture := by
  refine ⟨unitBellLinear, witnessBehavior, witness_mem_convex, ?_⟩
  intro q hq
  change unitBellScore q < unitBellScore witnessBehavior
  rw [unit_witness_value]
  exact lt_of_le_of_lt (convex_projective_unit_upper q hq) unit_bound_lt_witness

end Bell
