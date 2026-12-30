# Rational Hodge classes on mixed products of K3 moduli spaces: a conditional transfer from products of K3 surfaces

Version 2, 30 December 2026. Author: Alec Kriebel,
https://orcid.org/0009-0001-9320-500X.

**Correction.** Version 1 (6 October 2026) stated the main theorem as proved. It
is not proved: it relied on an OpenAI manuscript that has been withdrawn.
Version 2 states the result with the missing input as a hypothesis. See
`CORRECTION.md`.

## Result

X is a finite product of smooth projective moduli spaces M_i of stable sheaves,
stable twisted sheaves or Bridgeland-stable objects on complex projective K3
surfaces S_i, as in Bülles's Theorem 0.1. **If** the rational Hodge conjecture
holds for the products of the S_i with exponents a_i <= dim(M_i)/2, in middle
codimension, **then** it holds for X in every codimension. Theorem 1 of the paper
gives a weaker sufficient hypothesis for each single codimension. Proposition 6
lists special cases in which published theorems supply the hypothesis.

The transfer is due in substance to Arapura, Bülles, and Fu, Laterveer and Vial.
Only the codimension-by-codimension form of the hypothesis is added. No new case
of the Hodge conjecture is claimed.

## Files

- `main.tex`: source of the paper, with its bibliography.
- `CORRECTION.md`: what was wrong and what changed.
- `DEPENDENCY_LEDGER.md`: every cited input, and where it is used.
- `VALIDATION.md`: what was checked, and the limits of those checks.
- `supplement/conditional-transfer.md`, `audit/bulles_transfer.md`: version 1
  notes on the transfer. They were already conditional and are kept with a note.
- `checks/`: a script for the finite counts used in the paper.
- `superseded_v1/`: version 1 audits and checks of OpenAI manuscripts, three
  of them now withdrawn. Kept as a record. Start with `superseded_v1/NOTICE.md`.
- `ARCHIVE_MAP.json`: where each version 1 file went.
- `SHA256SUMS.json`: hashes of all other files.
- `reproduce.py`: checks the hashes, runs the finite check and builds the paper.

To reproduce, unpack the archive and run:

```sh
python3 reproduce.py
```

This needs Python 3.10 or later and Tectonic on PATH (tested with 0.16.9). The
PDF is written to `reproduced/paper.pdf`. Tectonic may download its TeX bundle on
first use. A successful run says nothing about the correctness of the proofs.

## AI use, review and licence

AI tools were used extensively for version 1. For version 2, Claude (Anthropic)
checked the withdrawal and the sources, worked out the statement and proofs,
drafted the text and reviewed it. The work has not been peer reviewed.

© 2026 Alec Kriebel. Distributed under CC BY 4.0,
https://creativecommons.org/licenses/by/4.0/. Third-party manuscripts are cited,
not included.
