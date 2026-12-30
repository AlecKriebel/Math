# AI reviews of version 2

All reviewers were AI agents (Claude Opus 5.6). None is a human referee.
Reviews 2, 3, 5 and 6 read an anonymous copy without the sections on checks, AI use and
version history.

Reviews 1 to 5 concern the first draft of 29 December 2026, which had three theorems. Its Theorem 1.2,
on products T^2 x S, was removed because J. Borsotti had proved it (see `LITERATURE.md`).
Theorem 1.3 on elliptic surfaces kept its number. Theorem 1.5 of the draft, on
deformations inside a ball, is now Theorem 1.2. Section 5 of the draft is now Section 3. Review 6
concerns the present paper.

## Review 1: only the statements, no proofs (2026-12-29)

Task: refute the three theorems or prove them from scratch.

Result: no refutation. The reviewer proved all three statements independently.

- Theorem 1.2: proof with Fredholm theory (index 0, kernel and adjoint kernel
  are the constants). The paper uses coercivity and Lax-Milgram, so these
  are two different proofs of the step that looked most fragile. Numerical check for genus 1.
- Theorem 1.3: same index count, plus surjectivity from the similarity principle.
- Theorem 1.5: a slightly different local model with the same mechanism.

Used in the paper:

- "positive" area form in Theorem 1.2;
- the Kähler hypothesis in Theorem 1.3 is automatic when chi(O_M) > 0, now stated and proved;
- the upper bound h^- <= 2 p_g for structures that agree with a complex structure
  outside a ball (Hartogs). This led to the exact value h^- = 3 when p_g = 2.

## Review 2: line by line, Sections 2 to 4 (2026-12-29)

Task: find errors in the text; recompute every formula.

Result: every theorem, proposition and lemma confirmed. All displayed formulas
recomputed by hand and by computer algebra; numerical tests for genus 1 and over
the Riemann sphere. Recommendation: minor revision. Fixed in response:

- a false side remark: zero sets of closed anti-invariant forms are contained in
  fibres, but need not be whole fibres when M is not minimal;
- the degree of the direct image of K_M is now justified when there are multiple
  fibres or (-1)-curves in fibres;
- the cutoff function in Lemma 4.1 takes values in [0, 1];
- the introduction no longer suggests that Theorem 1.2 follows from an index count;
- the description of Theorem 1.1 of Draghici-Li-Zhang now states its content (h^- <= 2);
- definitions of tamed, compatible and elliptic fibration, a reference for the simple
  connectivity of E(n), and several notation clashes;
- Theorem 1.3 now holds for every disc without critical values, not only a small one.

## Review 3: Section 5, consistency with known theorems, attributions (2026-12-29)

Task: find errors in the third result; test all three results against published
theorems; compare every attribution with the source.

Result: no mathematical error in the theorems and no contradiction with the
theorems that were tested (semicontinuity, birational invariance, generic
vanishing, bounds for tamed structures, metric-related structures,
Seiberg-Witten constraints, Chen-Zhang I and II, Hind-Tomassini). The reviewer
also located the sign error in Proposition 14 of the withdrawn Lejmi-Upmeier paper: with
the correct sign its relations (20) and (21) give no condition on the Nijenhuis
tensor. Recommendation: accept after minor revision. Fixed in response:

- the paper by Hind and Tomassini (2021) was not cited; it now is, with what it proves;
- a remark that was meant for h^- >= 3 included the case g = 1; reworded;
- the question of Tan, Wang and Zhou whether h^- = b^+ - 1 can be attained is
  cited as motivation, and their theorem on compatible structures replaces a less exact reference;
- journal data for Bonthrone-Zhang; exact lemmas for Gross-Wilson.

Followed up: the reviewer sketched a way to show that h^- = 3 exactly. The paper
now has a complete proof for every p_g >= 2, and shows that the structures are almost
Kähler if b_1 is even. These parts are newer than Reviews 1 to 3 and are covered by
Reviews 4 and 5.

## Review 4: only the sharper statement of Theorem 1.5, no proof (2026-12-29)

Task: refute the statement that h^- = 3 exactly for a deformation inside a ball,
for every p_g >= 2, and that these structures are almost Kähler if b_1 is even.

Result: no refutation. The reviewer proved the statement independently. The local model
is the same up to coordinates. The upper bound uses the operator
L_f(h) = Im(f_z) h_{w wbar} - Im(f_w h_{z wbar}) and bumps that are added one at a time,
where the paper uses integrals against test forms. A separate computation with Taylor
polynomials, for one random deformation function that is not small, also found
a three-dimensional space of solutions. For the symplectic statement the reviewer
proved the openness theorem directly and pointed out that corrections by all closed
forms, not only exact ones, are needed. The paper cites the theorem.

## Review 5: the full text after all changes (2026-12-29)

Task: a complete referee report on the revised manuscript, with every formula recomputed.

Result: Theorems 1.2, 1.3 and 1.5 confirmed; no gap that affects them. Recommendation:
accept after minor revision. Fixed in response:

- a false reason in the proof of Theorem 1.3 (a frame of the direct image of K_M can vanish on
  a multiple fibre); the conclusion holds with a different argument, which the text now gives;
- a sentence in Section 6 that was wrong for integrable structures and for K3 surfaces;
- credit to Draghici, Li and Zhang for the first nonintegrable examples with h^- = 2;
- the converse direction in the proof of Theorem 1.3, which other places used;
- dependence of J_tau on the chosen section, the condition on eps in Lemma 5.1, an
  explicit form of the L^2 estimate, and several notation clashes.

## Review 6: the full text of the present paper (2026-12-30)

Task: break the two theorems, check every remark, and compare all attributions with the sources,
including the text of Borsotti's preprint.

Result: Theorems 1.2 and 1.3 confirmed step by step, no error or gap. Neither theorem is contained in
Borsotti's preprint. Recommendation: minor revision. Fixed in response:

- the remark on the dimension P_1 now credits the argument to Chen and Zhang and to Borsotti;
- the introduction says that Borsotti also changes the modulus over arbitrarily small discs with a fixed symplectic form;
- three sentences that claimed too much or were blurred: which elliptic surfaces attain the largest value,
  the range covered by the two theorems, and the statement on Im(Omega);
- definitions of p_g and b^+ at their first use, the hypotheses of Lemma 4.1, and three notation clashes.

Added after the review, at the reviewer's suggestion: Remark 4.3 (Theorem 1.3 also holds if chi(O_M) = 0 and the
direct image R^1 of the structure sheaf is not trivial). The argument was checked once more by the agent that wrote the text; there was no further review.

Not checked by any reviewer against the source, because no text was available: the section and
theorem numbers in the books of Barth-Hulek-Peters-Van de Ven and Gompf-Stipsicz, and the paper of Hofer-Lizan-Sikorav.
