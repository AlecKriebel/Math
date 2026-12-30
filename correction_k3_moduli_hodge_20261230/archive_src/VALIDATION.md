# What was checked, and the limits

30 December 2026. All checks named here were done by an AI system, Claude
(Anthropic). There has been no peer review and no formal verification. Version 1
is a warning: its automated audits examined the withdrawn proof and accepted the
step that turned out to be wrong.

## Checked

- **Withdrawal.** The OpenAI repository's `history.md` and the notices for the
  three manuscripts were read on 30 December 2026. arXiv, the OpenAI repository
  and the web were searched for a repaired or replacement proof; none was found.
- **Proof.** Theorem 1, Corollary 2, Lemmas 3 and 4 and Proposition 6 were
  re-derived and then reviewed by separate instances of Claude that were not told
  of earlier findings.
- **Sources.** The cited statements were read in the arXiv versions named in the
  bibliography. For Floccari–Fu, Floccari–Fu–Zhang, Markman's second
  article and the rStation posts this means the statements only. OpenAI's manuscript
  on CM abelian varieties was not read for this version. Exceptions: Zarhin's article and the journal version of Ramón
  Marí's article were not read. They are used as quoted by Arapura and Varesco.
- **Finite counts.** `checks/check_counts.py` confirms, with exact arithmetic:
  the largest number of T-factors in H^{2p}(S^[n]) is min(p, 2n-p) for n <= 14;
  the invariants of SO(r) in the b-th tensor power, b < r, have the dimension
  given by products of the quadratic form, and one extra class appears at b = r,
  for r from 3 to 8; c_2 of four copies of W is 4 c_2(W) if c_1(W) = 0; and rank 21
  gives the bound dim X <= 40.
- **The CM example at the end of Section 4.** The same script computes the Hodge
  groups of products of the four CM abelian surfaces attached to a quartic CM field
  with Galois group D4: dimension 2 for one, 4 for each pair, and 4, not 6, for each
  triple. In H^4 of a triple there are 19 Hodge classes, and 15 come from divisors.

## Not checked, not claimed

- The hypothesis of Theorem 1 is open in general.
- The finite counts test bookkeeping. They say nothing about algebraic cycles.
- The proofs in the cited papers were not re-derived in full.
- The unrefereed manuscripts named in the paper were not checked.
- Nothing is claimed for singular or merely semistable moduli spaces, arbitrary
  deformations of K3^[n] type, moduli spaces on abelian surfaces, or the integral
  or generalized Hodge conjecture.
