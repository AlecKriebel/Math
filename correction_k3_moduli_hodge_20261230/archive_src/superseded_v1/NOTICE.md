# Superseded files from version 1

Version 1 (6 October 2026, https://doi.org/10.5281/zenodo.23204176) used
OpenAI's manuscript *The rational Hodge conjecture for products of K3 surfaces*
as a proved theorem. OpenAI has withdrawn it, together with *Algebraicity of
Kuga–Satake Correspondences for K3 Surfaces* and *Algebraicity of Weil classes
on split abelian eightfolds*. See `../CORRECTION.md`.

This folder holds the version 1 files that audited the OpenAI manuscripts,
listed their hashes, or checked finite identities from their proofs. Nothing in
version 2 depends on them.

**The audits missed the error.** The proof cancels double points of an immersed
Lagrangian with a theorem of Eliashberg and Murphy, which needs a signed count
equal to zero. OpenAI's notice says the count is not zero, because the reverse
stabilization traces have the opposite sign to the one used. Two of the audits
here looked at this step and accepted it:

- `audit/realization_audit.md`, item "Double-point cancellation";
- `audit/ks_geometry_audit.md`, the paragraph on the Eliashberg–Murphy theorem.

The other audits took this step as given or did not discuss it. The version 1
ledger (`DEPENDENCY_LEDGER.md`, section D2) then stated "No demonstrated
substantive gap remains in these scoped deductions". That statement was wrong.

The scripts and result files in `checks/` still run and give the recorded
numbers. They check finite sign, spin and counting identities. They do not
support the withdrawn theorem and never tested the wrong sign.

The three `audit/cm_*.md` files, part of
`audit/root_cm_and_deformation_audit.md`, and `checks/verify_hecke_counts.py` with
its result file `checks/hecke_counts.json` are about a different OpenAI
manuscript, *The rational Hodge conjecture for CM abelian varieties*, which has
not been withdrawn. Version 2 does not use it either.

`upstream-citations.bib` and `UPSTREAM_MANIFEST.json` list the manuscripts as they
were on 6 October 2026, before the withdrawal.

Each Markdown file here, and the `.bib` file, has a note added at the top. Below
that note, and in all other files, the text is as in version 1.
