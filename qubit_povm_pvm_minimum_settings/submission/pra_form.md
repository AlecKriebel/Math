# Text for the Physical Review A submission form

Submit at <https://authors.aps.org/Submissions/>. Upload [main.pdf](../paper/main.pdf) as the manuscript. A single PDF is enough for the first submission. The TeX files in [arxiv_source.tar.gz](arxiv_source.tar.gz) are needed only if the journal asks for them.

| Field | Entry |
| --- | --- |
| Journal | Physical Review A |
| Article type | Regular Article |
| Section | Quantum Information Science |
| Author and corresponding author | Alec Kriebel |
| Affiliation | Independent Researcher |
| ORCID | 0009-0001-9320-500X |

## Title

```text
Projective measurements suffice for qubit pairs in two-setting Bell experiments
```

## Abstract

```text
How many measurement settings does a bipartite Bell experiment need before generalized measurements (POVMs) on qubits can outperform projective ones? We prove that two settings per party are never enough if the parties share randomness and the state can be chosen freely. For any finite number of outcomes, every two-setting behavior of a pair of qubits is a shared-randomness mixture of behaviors of projective measurements on possibly different two-qubit states, and hence of relabeled two-outcome quantum behaviors. This gives explicit qubit bounds for arbitrary two-setting Bell functionals. The qubit maximum of the d-outcome Collins–Gisin–Linden–Massar–Popescu expression is exactly 2 + (√2 − 1)d/(d − 1). For d > 2 this value was known only numerically and for few outcomes. Any larger value certifies Schmidt number at least three. With three settings on one side and two on the other, Vértesi and Bene exhibited a qubit advantage for generalized measurements, so this input architecture is minimal. We also give a rational Bell functional for it that a generalized qubit measurement raises above 3.477, whereas a sum-of-squares certificate bounds all projective qubit strategies by 3.46. This certified advantage survives up to 0.55% of white noise. With two settings per party, generalized measurements do have an advantage on a fixed maximally entangled state and for four or more parties, as we show by examples. The two-setting simulation, the three-by-two separation, and its minimality are formally verified in Lean.
```

## Data availability

```text
The Lean proofs, the proof for three parties, the exact Bell coefficients and qubit strategies, the sum-of-squares certificate, the verification scripts, and the data of Fig. 1 are publicly available at Zenodo, https://doi.org/10.5281/zenodo.25766155.
```

## Conflicts of interest

```text
The author declares no competing interests and received no external funding.
```

## AI use disclosure

```text
The author directed the research and selected its claims, and used generative AI tools throughout. OpenAI ChatGPT and Codex (GPT-5.6 Sol in July 2026, later mainly GPT-6 Astra, GPT-6.1 Sol, and GPT-6.2 Sol) assisted with mathematical exploration and derivations, literature search, programming, the Lean formalization, writing, and a pre-submission revision. Anthropic Claude Fable 5 reviewed the first version through claude.ai. Claude Fable 5.2 and Claude Opus 5.6, both used through Claude Code, checked the proofs, the bibliography, and the formal statements, searched the literature, and drafted and revised text. Claude Opus 5.6 also derived the bounds in Theorem 8 and Corollary 9, the functional (10) with its certificate and formal proof, and the examples of Sec. XI, and wrote the programs for the three-party example and the code that computes and draws the values in Fig. 1. The author had the results checked with these tools through repeated derivations, exact arithmetic, numerical searches for counterexamples, and the Lean verification described in Appendix F, and takes responsibility for the content of the manuscript.
```

## Cover letter

```text
Dear Editors,

Please consider the manuscript “Projective measurements suffice for qubit pairs in two-setting Bell experiments” for publication as a Regular Article in Physical Review A (quantum information science).

The question. At fixed local dimension, generalized measurements (POVMs) are more general than projective ones. Gisin asked whether a Bell inequality can reveal the difference. Vértesi and Bene showed that it can for qubits, with three settings on one side and two on the other [Phys. Rev. A 82, 062115 (2010)]. Two settings per party, the case of the CHSH and CGLMP inequalities, has remained open. For the three-outcome CGLMP inequality there is numerical evidence that POVMs do not help [Moroder et al., Phys. Rev. Lett. 111, 030501 (2013)], and Navascués et al. stated this as a conjecture [Phys. Rev. A 92, 042117 (2015)]. We know of no earlier proof when both parties have more than two outcomes.

The results.

1. With two settings per party and any finite number of outcomes, every two-qubit POVM behavior is a shared-randomness mixture of projective two-qubit behaviors. Three settings against two is therefore the minimum at which POVMs can raise the two-qubit maximum of a Bell functional. The paper also shows where the equality ends. It fails if the state is fixed to be maximally entangled, and two settings per party are then enough. Gisin posed the problem for a given state. The equality also fails for four or more parties, and a proof in the verification files extends this to three. For Bell functionals on qubits, this answers a question left open by Cerf and Ollivier [arXiv:2603.26875].
2. This gives an explicit qubit bound for every two-setting Bell functional. For the d-outcome CGLMP expression the qubit maximum is exactly 2 + (√2 − 1)d/(d − 1), which proves the numerical value at d = 3 and extends it to every d.
3. A larger value certifies Schmidt number at least three without assumptions about the devices, with an explicit noise threshold for each d.
4. A rational three-by-two Bell functional, which follows the construction of Vértesi and Bene, has a qubit POVM value above 3.477, while a printed sum-of-squares certificate bounds all projective qubit strategies by 3.46. The certified advantage survives 0.55% of white noise. The figures for the two earlier three-by-two functionals are 0.25%, compared with projective measurements on the same state, and 0.036%.

We believe the paper suits the readers of Physical Review A because it settles a question raised by work published in the journal and turns the answer into bounds that apply directly to two-setting experiments.

Verification. The proofs in the manuscript are complete and can be read without software. Only one remark, on three parties, refers to a proof in the verification files, which uses a short program with exact arithmetic. The two-setting theorem, the three-by-two separation, and its minimality are in addition formalized in Lean 4. The CGLMP value, the general bound, the Schmidt-number statement, the noise analysis, and the examples with a fixed state or more parties are not formalized.

Use of AI tools. Generative AI tools were used substantively for derivations, programming, formalization, writing, and pre-submission review. The manuscript contains a statement that names the tools and their roles. I directed the work and take full responsibility for its content.

Prior posting. The manuscript is public as a preprint on Zenodo, together with the proofs and data (https://doi.org/10.5281/zenodo.21699160). The submitted version differs from preprint version 2.1.0 only by two added sentences on earlier work and a more detailed AI use disclosure. The same files are in a public repository (https://github.com/AlecKriebel/Math). The first version, of July 2026, had the title “Minimum Bell-Setting Complexity for Qubit POVM–PVM Separation”. The manuscript has not been published in a journal and is not under consideration elsewhere.

Sincerely,

Alec Kriebel
Independent Researcher
me@aleckriebel.com
ORCID 0009-0001-9320-500X
```
