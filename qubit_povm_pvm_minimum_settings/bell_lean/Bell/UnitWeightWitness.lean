import Bell.UnitWeightSeparation
import Bell.StrengthenedWitness

/-!
# A slightly less entangled state improves the unit-weight value

The value (16 + 2 √1258)/25 is attained by actual qubit measurements on the
state with Schmidt coefficients a, b, where a² - b² = 4/√1258. The effects are
those of `StrengthenedWitness` with new parameters. No optimality is claimed.
-/
noncomputable section
open scoped Bell.Entrywise BigOperators Matrix ComplexOrder
namespace Bell.UnitStrengthened
open Bell.Strengthened (coefficient)

abbrev r : ℝ := Real.sqrt 1258
abbrev a : ℝ := Real.sqrt ((r+4)/(2*r))
abbrev b : ℝ := Real.sqrt ((r-4)/(2*r))
abbrev k : ℝ := 3*b/(5*a)
abbrev z : ℝ := r/50
abbrev x : ℝ := a*b*r/25

theorem r_sq : r^2=1258 := Real.sq_sqrt (by norm_num)
theorem r_pos : 0<r := Real.sqrt_pos.mpr (by norm_num)
theorem r_gt_four : 4<r := by nlinarith [r_sq,r_pos]
theorem a_pos : 0<a := Real.sqrt_pos.mpr (div_pos (by linarith [r_pos]) (by positivity))
theorem b_pos : 0<b := Real.sqrt_pos.mpr (div_pos (by linarith [r_gt_four]) (by positivity))
theorem a_sq : a^2=(r+4)/(2*r) := Real.sq_sqrt (by positivity)
theorem b_sq : b^2=(r-4)/(2*r) :=
  Real.sq_sqrt (div_nonneg (sub_nonneg.mpr r_gt_four.le) (by positivity))

theorem scaled_a_sq : 2*r*a^2=r+4 := by
  rw [a_sq]
  field_simp [r_pos.ne']
theorem scaled_b_sq : 2*r*b^2=r-4 := by
  rw [b_sq]
  field_simp [r_pos.ne']

theorem state_norm : a^2+b^2=1 := by
  rw [a_sq,b_sq]
  field_simp [r_pos.ne']
  <;> ring

theorem k_a : k*a=3*b/5 := by
  dsimp [k]
  field_simp [a_pos.ne']
  <;> ring

theorem b_lt_a : b<a := by
  have hs : 2*r*(a^2-b^2)=8 := by linarith [scaled_a_sq,scaled_b_sq]
  have hd : 0<a^2-b^2 := by
    by_contra hn
    have : 2*r*(a^2-b^2) ≤ 0 :=
      mul_nonpos_of_nonneg_of_nonpos (by positivity) (le_of_not_gt hn)
    linarith
  nlinarith [a_pos,b_pos]

theorem k_sq_lt_one : k^2<1 := by
  have hk : 0≤k := by dsimp [k]; positivity
  have hlt : k<1 := by
    dsimp [k]
    apply (div_lt_one (by positivity : (0 : ℝ)<5*a)).mpr
    linarith [b_lt_a,a_pos,b_pos]
  nlinarith

theorem r_product_sq : r^2*(a*b)^2=621/2 := by
  calc
    _ = ((2*r*a^2)*(2*r*b^2))/4 := by ring
    _ = ((r+4)*(r-4))/4 := by rw [scaled_a_sq,scaled_b_sq]
    _ = 621/2 := by nlinarith [r_sq]

theorem observable_norm : z^2+x^2=1 := by
  have hp := r_product_sq
  dsimp [x,z]
  nlinarith [r_sq,hp]

theorem coefficient_normalized :
    Matrix.trace (coefficient a b * (coefficient a b).conjTranspose)=1 := by
  have he (u v : ℝ) : Matrix.trace (coefficient u v * (coefficient u v).conjTranspose) =
      ((u^2+v^2 : ℝ) : ℂ) := by
    simp [coefficient, Matrix.trace, Matrix.diag, Matrix.mul_apply,
      Matrix.conjTranspose_apply, Fin.sum_univ_succ, pow_two]
  rw [he, state_norm]
  norm_num

def strategy : Strategy separatorArchitecture where
  state := pureState (coefficient a b) coefficient_normalized
  alice i := ⟨Strengthened.aliceEffect z x k i,
    Strengthened.alice_positive z x k observable_norm k_sq_lt_one.le i,
    Strengthened.alice_normalized z x k i⟩
  bob i := ⟨Strengthened.bobEffect i, Strengthened.bob_positive i, Strengthened.bob_normalized i⟩

set_option maxRecDepth 100000 in
set_option maxHeartbeats 2000000 in
/-- Polynomial expansion valid before imposing any parameter relations. -/
theorem parameter_score (a b z x k : ℝ) :
    unitBellScore (fun i j u v => born (pureDensity (coefficient a b))
      (Strengthened.aliceEffect z x k i u) (Strengthened.bobEffect j v)) =
      4*x*a*b+2*z*(a^2+b^2)+(3/10)*(k*a+b)^2+(4/5)*(1-k^2)*a^2 := by
  unfold unitBellScore chshScore correlation
  simp only [pureDensity_born, localTrace_apply]
  simp only [aliceSign,bobSign,Strengthened.aliceEffect,Strengthened.bobEffect,
    Strengthened.auxiliary,polarEffect,coefficient,Matrix.trace,Matrix.diag,Matrix.mul_apply,
    Matrix.transpose_apply,Matrix.conjTranspose_apply,Fin.sum_univ_succ,Fin.sum_univ_zero]
  simp [Matrix.cons_val_two, Matrix.cons_val_three, map_ofNat, ← Complex.ofReal_pow, Complex.mul_re, Complex.mul_im]
  ring

theorem auxiliary_value :
    (3/10)*(k*a+b)^2+(4/5)*(1-k^2)*a^2=(16+16/r)/25 := by
  have hk : k^2*a^2=(3*b/5)^2 := by nlinarith [congrArg (fun t : ℝ => t^2) k_a]
  rw [k_a]
  have he : (3/10)*(3*b/5+b)^2+(4/5)*(1-k^2)*a^2=
      (4/5)*a^2+(12/25)*b^2 := by nlinarith [hk]
  rw [he,a_sq,b_sq]
  field_simp [r_pos.ne']
  <;> ring

theorem locking_value : 4*x*a*b+2*z*(a^2+b^2)=100/r := by
  rw [state_norm]
  have hp := r_product_sq
  have hq := r_sq
  apply (eq_div_iff r_pos.ne').mpr
  dsimp [x,z]
  nlinarith [hp,hq]

/-- The radical value is attained by actual qubit measurements. -/
theorem value : unitBellScore strategy.behavior=(16+2*Real.sqrt 1258)/25 := by
  change unitBellScore (fun i j u v => born (pureDensity (coefficient a b))
    (Strengthened.aliceEffect z x k i u) (Strengthened.bobEffect j v)) = _
  rw [parameter_score,show 4*x*a*b+2*z*(a^2+b^2)+(3/10)*(k*a+b)^2+
      (4/5)*(1-k^2)*a^2=
      (4*x*a*b+2*z*(a^2+b^2))+((3/10)*(k*a+b)^2+(4/5)*(1-k^2)*a^2) by ring,
    locking_value,auxiliary_value]
  change 100/r+(16+16/r)/25=(16+2*r)/25
  have hdiv : 2516/r = 2*r := by
    apply (div_eq_iff r_pos.ne').mpr
    nlinarith only [r_sq]
  calc
    _ = (16+2516/r)/25 := by ring
    _ = _ := by rw [hdiv]

end Bell.UnitStrengthened

namespace Bell

theorem unit_strengthened_attainment :
    ∃ p ∈ rawPOVM separatorArchitecture, unitBellScore p = (16 + 2 * Real.sqrt 1258) / 25 :=
  ⟨UnitStrengthened.strategy.behavior, ⟨UnitStrengthened.strategy, rfl⟩, UnitStrengthened.value⟩

end Bell
