# Research log: correction of the K3 moduli preprint

Goal: prepare, but not post, a corrected version of
https://doi.org/10.5281/zenodo.23204176. Times are EST on 30 December 2026.
"Complete" is a best guess of progress towards a package that is ready for Alec.

## Checkpoint 1, about 16:45. Sources and withdrawal. 20% complete

- Copied the published PDF, archive, metadata and the upstream notices to
  `original/`. The PDF from Zenodo and the one in the repository are identical
  (SHA-256 483a6edff902...).
- **Withdrawal confirmed** in the live `history.md` and the live notices of
  `github.com/openai/math` (main at 0364b3e06d1c). Three manuscripts are withdrawn:
  Weil classes on split abelian eightfolds; Kuga–Satake correspondences for K3
  surfaces; products of K3 surfaces.
- **Two dates.** The notices say "Withdrawn on October 6, 2026". The history lists the
  withdrawal under October 7. The commit with the notices is from 8 October 2026,
  05:03 UTC, which is the evening of 7 October in California. The paper gives both
  dates.
- **No repair found** in the OpenAI repository, on arXiv or on the web. Lekili and
  Sheridan (arXiv:2610.30976v2) confirm the sign error independently.
- Unrefereed related posts exist (rStation papers 29 and 107; a note on alphaXiv; a
  Preprints.org manuscript on abelian varieties). None is a replacement. Not checked
  and not used.

## Checkpoint 2, about 16:50. Mathematics. 45% complete

- **Every use of withdrawn work in version 1:** the main input of Theorem 1, and the
  remark that the Kuga–Satake manuscript removes the restriction in the quadratic-locus
  manuscript. The paper does not cite the eightfolds manuscript. One audit in the
  archive does.
- **Sharper hypothesis.** A correspondence from S to M acts as zero on T(S) unless it
  sends T(S) to degree 2 or higher, so each factor T(S) uses at least one codimension.
  Hard Lefschetz on each factor then gives a_i <= dim(M_i)/2.
- **Non-fine moduli.** Bülles starts from a quasi-universal family. The diagonal formula
  fails for it when the multiplicity is larger than 1. The proof now works on a
  projective bundle over M that carries a universal family.
- Bülles's bound 1 <= k <= dim M does not cover dimension 0. Treated directly.
- **Novelty is small.** Arapura 2006, Lemma 4.2, allows reducible varieties. With
  Bülles's theorem it gives the conditional statement at once.
- **Unconditional cases** taken only from published theorems: Lefschetz; Buskin and
  Huybrechts; Varesco; Floccari; Zarhin.
- **Not used on purpose:** Ramón Marí's statement for products of several different
  abelian surfaces. Its proof reduces to pairs of factors. Three or more non-isogenous
  CM abelian surfaces from the same quartic CM family can have further Hodge classes, so
  I could not confirm the step. The paper cites only the case of powers of one CM K3
  surface, through Varesco.

## Checkpoint 3, about 17:01. Drafts. 65% complete

- Paper written and built (7 pages, no overfull boxes or undefined references).
- Archive rebuilt. **Version 1's automated audits had accepted the wrong step**
  (`realization_audit.md` and `ks_geometry_audit.md`). The new archive says so.
- The old finite checks still run and match. They never tested the wrong sign.
- New check script for the counts in the paper passes.
- Metadata, change list, recommendation and withdrawal text drafted.
- Nothing committed, pushed or posted.

## Checkpoint 4, 17:16. After review round 1. 75% complete

- **Important finding.** The bound by half the dimension is not new. Fu, Laterveer and
  Vial published it in 2021. The novelty of the note is now only the form of the
  hypothesis for each codimension.
- Checked by computation: for two CM abelian surfaces from the two types of a quartic
  field with group D4, and one from the reflex field, all pairs have independent Hodge
  groups, but the triple has a Hodge group of dimension 4 instead of 6. So reducing to
  pairs is not enough in general. This confirms the decision in checkpoint 2.
- The proof of Lemma 4 now checks the conditions of Markman's lemma directly.
- All findings and changes are in `REVIEW_LOG.md`. Round 2 follows with new reviewers.

## Checkpoint 5, 17:28. After review round 2. 85% complete

- No false statement was found in round 2. One missing step in the proof of Lemma 4 is
  now written out. Credits to Varesco and to Floccari, Fu and Zhang added.
- The gap in the arXiv version of Ramón Marí's article was already public (rStation paper
  6, 17 October 2026). It is not a finding of this project. The paper cites that post.
- The check script now also computes the example with CM abelian surfaces: Hodge group
  dimensions 2, 4, 4; in H^4 of a triple 19 Hodge classes, 15 from divisors.
- Paper rebuilt: 8 pages, no overfull boxes or undefined references, every page viewed.
- Round 3 follows with new reviewers. Nothing committed, pushed or posted.

## Checkpoint 6, 17:39. After review round 3. 90% complete

- **Important credit.** Floccari and Fu (arXiv:2607.07528, first posted 8 July 2026)
  already have many mixed products of K3^[n]-type varieties, before version 1 of this
  note. It is now credited in Section 2 and at the end of Section 4.
- Round 3 derived every proof again and found no gap and no false statement.
- Paper rebuilt (8 pages), every page viewed. Round 4 follows with new reviewers.
- Nothing committed, pushed or posted.

## Checkpoint 7, 17:48. Review round 4 clean. Package ready. 100% of the preparation

- Round 4 found no error and no misleading statement in the three files to be posted.
- Final files (SHA-256): `paper.pdf` 2612aec2..., `source-and-verification.zip`
  f394dfe1..., `zenodo-metadata-v2.json` abab802a...
- Strongest result: the conditional Theorem 1, and the special cases in Proposition 6 that
  follow from published theorems. Remaining gap: the hypothesis itself, the rational Hodge
  conjecture for products of K3 surfaces, is open in general.
- Not checked: Zarhin's original article, the journal version of Ramón Marí's article, the
  proofs in the unrefereed papers that are only named, and pages on aleckriebel.com.
- **Nothing was posted, committed or pushed.** Posting, and the choice between a new
  version and a withdrawal, are Alec's.

## Checkpoint 8, 17:56. Decision: post version 2, later

- Alec chose version 2 over a withdrawal, and asked for a plan. This is not yet the
  go-ahead to publish.
- `posting/POSTING_PLAN.md` lists the steps. Drafts for the version 1 notice and for the
  GitHub folder are next to it.
- Wrong file paths in the metadata file fixed. The paper and archive are unchanged. The
  metadata file is now df97ca79...
- Zenodo was not contacted. Nothing was posted, committed or pushed.

## Checkpoint 9, 18:05 to 18:07. Version 2 published

- Alec approved the posting plan. Version 2 was published on Zenodo at 23:05 UTC as
  record 25814470, https://doi.org/10.5281/zenodo.25814470. The deposit tool verified the metadata and both files, and the
  DOI resolves.
- **The notice on the version 1 record is not published.** When the edit was saved as a
  draft, Zenodo dropped the record's OAI identifier (`oai:zenodo.org:23204176`). The tool
  refuses to publish in that state, which did not occur in 47 earlier edits. A second try
  gave the same result. The draft was discarded; the public version 1 record is unchanged.
- The version 1 folder on GitHub now has a README with the correction, and notes at the top
  of the files that state the theorem.

## Checkpoint 10, 18:10. Public pages checked. 90% of the posting plan

- Downloaded without signing in: `paper.pdf` and `source-and-verification.zip` match the
  local files (SHA-256). One earlier download of the archive gave a different hash; a second
  download and Zenodo's own checksum both match, so that was a failed download.
- The version 1 record is unchanged, and Zenodo no longer marks it as the latest version.
- GitHub commit `b8ed01c9d`. The tracking sheet was updated and read back.
- https://aleckriebel.com/research/mixed-k3-moduli-hodge-classes/ still states the old
  theorem as proved. Not changed.
- Open: the version 1 notice and that page.

## Checkpoint 11, 18:20. Version 1 marked as superseded. 95% of the posting plan

- Alec chose Zenodo's website editor for the version 1 notice, and signed in. The website's
  draft kept both identifiers, unlike the draft made by the deposit tool.
- Published at about 18:18: "[Superseded]" before the title, and the notice above the old
  description. Compared with the public record from before: only the title and the
  description changed. The old description, both files, the DOI and the OAI identifier are
  the same. DataCite shows the new title.
- Open: https://aleckriebel.com/research/mixed-k3-moduli-hodge-classes/.
