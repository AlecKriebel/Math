# Cover letter for Physical Review A

Dear Editors,

Please consider the manuscript **“Projective measurements suffice for qubit pairs
in two-setting Bell experiments”** for publication as a Regular Article in
*Physical Review A* (quantum information science).

**The question.** At fixed local dimension, generalized measurements (POVMs) are
more general than projective ones. Gisin asked whether a Bell inequality can
reveal the difference. Vértesi and Bene showed that it can for qubits, with three
settings on one side and two on the other [Phys. Rev. A 82, 062115 (2010)]. Two
settings per party, the case of the CHSH and CGLMP inequalities, has remained
open. For the three-outcome CGLMP inequality there is numerical evidence that
POVMs do not help [Moroder et al., Phys. Rev. Lett. 111, 030501 (2013)], and
Navascués et al. stated this as a conjecture [Phys. Rev. A 92, 042117 (2015)]. We
know of no earlier proof when both parties have more than two outcomes.

**The results.**

1. With two settings per party and any finite number of outcomes, every
   two-qubit POVM behavior is a shared-randomness mixture of projective
   two-qubit behaviors. Three settings against two is therefore the minimum at
   which POVMs can raise the two-qubit maximum of a Bell functional. The paper
   also shows where the equality ends. It fails if the state is fixed to be
   maximally entangled, and two settings per party are then enough. Gisin posed
   the problem for a given state. The equality also fails for four or more
   parties, and a proof in the verification files extends this to three. For Bell
   functionals on qubits, this answers a question left open by Cerf and Ollivier
   [arXiv:2603.26875].
2. This gives an explicit qubit bound for every two-setting Bell functional.
   For the d-outcome CGLMP expression the qubit maximum is exactly
   2 + (√2 − 1)d/(d − 1), which proves the numerical value at d = 3 and extends
   it to every d.
3. A larger value certifies Schmidt number at least three without assumptions
   about the devices, with an explicit noise threshold for each d.
4. A rational three-by-two Bell functional, which follows the construction of
   Vértesi and Bene, has a qubit POVM value above 3.477,
   while a printed sum-of-squares certificate bounds all projective qubit
   strategies by 3.46. The certified advantage survives 0.55% of white noise. The
   figures for the two earlier three-by-two functionals are 0.25%, compared with
   projective measurements on the same state, and 0.036%.

We believe the paper suits the readers of Physical Review A because it settles
a question raised by work published in the journal and turns the answer into
bounds that apply directly to two-setting experiments.

**Verification.** The proofs in the manuscript are complete and can be read
without software. Only one remark, on three parties, refers to a proof in the
verification files, which uses a short program with exact arithmetic. The
two-setting theorem, the three-by-two separation, and its minimality are in
addition formalized in Lean 4. The CGLMP value, the general bound, the
Schmidt-number statement, the noise analysis, and the examples with a fixed state
or more parties are not formalized.

**Use of AI tools.** Generative AI tools were used substantively for
derivations, programming, formalization, writing, and pre-submission review.
The manuscript contains a statement that names the tools and their roles. I
directed the work and take full responsibility for its content.

**Prior posting.** The manuscript is public as a preprint on Zenodo, together
with the proofs and data (https://doi.org/10.5281/zenodo.21699160). The submitted
version differs from preprint version 2.1.0 only by two added sentences on
earlier work and a more detailed AI use disclosure. The same files are in a public repository
(https://github.com/AlecKriebel/Math). The first version, of July 2026, had the title “Minimum Bell-Setting Complexity for Qubit
POVM–PVM Separation”. The manuscript has not been published in a journal and is
not under consideration elsewhere.

Sincerely,

Alec Kriebel  
Independent Researcher  
`me@aleckriebel.com`  
ORCID 0009-0001-9320-500X
