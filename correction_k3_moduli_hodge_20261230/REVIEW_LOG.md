# Review log

Each round uses new, independent reviewers (separate instances of Claude). They get
the current files and a task. They are told not to read this log, the research log or
any earlier findings. I check every finding myself before changing anything.
"Imprecise" means a reader could be misled. Matters of taste are logged but do not
count.

## Round 1 (30 December 2026, finished before 17:16 EST)

Files: `paper.pdf` b7735b57..., archive f8a85ce0...

**Reviewers and tasks.** (A) Attack Theorem 1, Corollary 2, Lemmas 3 and 4 and the
proofs. (B) Attack Proposition 6, the examples and the credit to earlier work. (C)
Check every fact, quotation, date, citation and the consistency of all files.

**Result: not clean.** No error in the theorem or the proofs. One false claim of
novelty, one wrong number in a script, and several imprecise statements.

| # | Finding | Decision and change |
|---|---|---|
| 1 | **Error (B).** The paper claimed the bound a_i <= dim(M_i)/2 as its own addition. Fu, Laterveer and Vial (2021), Theorem 1.1, already have it | Confirmed in arXiv:2002.05490v2. Cited; claim removed from paper, abstract, metadata, CHANGES and RECOMMENDATION |
| 2 | **Error (C).** `check_counts.py` cites "Proposition 5(d)"; it is 6(d) | Fixed |
| 3 | (C) README names a review log that did not exist yet | This file |
| 4 | (A, C) The paper said that Bülles and Marian–Zhao "show" the diagonal formula for twisted sheaves and stable objects. Bülles only states it; Marian–Zhao treat untwisted surfaces | Confirmed. The paper now checks the hypotheses of Markman's Lemma 4 itself, in all cases |
| 5 | (A) If only the Hilbert polynomial is fixed, M can have components of different dimension | Confirmed. The Mukai vector is now fixed in Theorem 1 |
| 6 | (A) The equivalence after Corollary 2 needs several factors over one surface | Added |
| 7 | (A, B, C) "Exactly what is needed" for a condition that is only sufficient | Now "explicit sufficient condition", in all files |
| 8 | (B, C) Arapura's unconditional cases (Kummer surfaces, Picard number at least 19) were not mentioned | Added in Section 2 and Proposition 6(c), (d) |
| 9 | (B) The example S^[n], n <= 20, is misleading, because more is known or can be shown for such spaces | Example removed; Arapura's result on symmetric powers cited |
| 10 | (B) Ramón Marí's paper states more (all products of abelian surfaces), but its proof has a gap for three or more CM factors | I computed the example: Hodge group of dimension 4, not 6, and four extra classes. The paper now says why this case is not listed |
| 11 | (C) Floccari and Fu, arXiv:2607.07528, Corollary 13.4, covers more products of different surfaces | Confirmed and cited |
| 12 | (C) `VALIDATION.md` said the script confirms the factor 4 for two copies of the family; it only does arithmetic | Reworded |
| 13 | (C) One old check concerns a manuscript that is not withdrawn; the old `.bib` had no warning | `NOTICE.md` corrected, note added to the `.bib` file |
| 14 | (C) An rStation post is dated by its second version | Now "version 2" |

Taste, adopted: irreducibility of T(S) explained; clashing notation in Lemma 4
changed; credit to the person who first pointed out the sign error; author of one
rStation post; arXiv versions added. Taste, not adopted: extending Proposition 6(c) to
Picard number at least 17 (an improvement, not a correction; listed in
`RECOMMENDATION.md`).

## Round 2 (30 December 2026, corrections finished 17:28 EST)

Files: `paper.pdf` e9e4f5d9..., archive 3651cd22...

**Reviewers and tasks.** Two new reviewers. (A) Attack all of the mathematics and every
use of a cited theorem. (B) Check every fact, quotation, date, credit and the consistency
of all files.

**Result: no false statement found, but not clean.** One step of a proof was missing, and
several credits or descriptions were incomplete.

| # | Finding | Decision and change |
|---|---|---|
| 1 | (A) Lemma 4 says that H^1(W) is a line bundle on P x_M P. The proof only shows this on the level of points | Confirmed. The missing argument (relative duality, then reducedness) is now in the proof |
| 2 | (A) The diagonal formula for stable objects in any 2-Calabi–Yau category is already in Floccari, Fu and Zhang (2021), Proposition 5.2. Markman's Section 3 should be cited with his Theorem 1 | Confirmed in arXiv:1911.06572v4. Cited |
| 3 | (A, B) "Only classes in tensor products of transcendental parts matter" was listed as an addition. It is well known | Confirmed (Varesco, Lemma 1.2; Arapura, proof of Theorem 3.16). Now credited; only the form for each codimension is called an addition |
| 4 | (A) The first sentence of Corollary 2 needs the splitting of H^*(S) as well as the theorem of Fu, Laterveer and Vial | Added |
| 5 | (B) "We could not confirm the reduction to pairs" is too weak, and the gap is already public in an rStation post | Confirmed in rStation paper 6, Section 5.2. The paper now states what fails and cites it. The computation is in `check_counts.py` |
| 6 | (B) An rStation post of 6 December 2026 claims a larger range than the example with dimension 40 | Confirmed (paper 226). Named in the paper as not checked |
| 7 | (B) Archive README: "most of them now withdrawn" is wrong; it is three | Fixed |
| 8 | (B) The ledger left out some cited results and described Arapura's Lemma 3.12 loosely | Completed and reworded |

Taste, adopted: clearer wording in the notice on page 1; where the old text of rewritten
files can be found; "much weaker" for "much smaller" in the recommendation; a banner on
the old ledger that names its wrong sentence. Taste, not adopted: citing OpenAI's
manuscript on CM abelian varieties for more cases, because it is unrefereed.

## Round 3 (30 December 2026, corrections finished 17:39 EST)

Files: `paper.pdf` c473f1d5..., archive 7176c8f5...

**Reviewers and tasks.** Two new reviewers. (A) Attack all of the mathematics. (B) Check
every fact, credit and the consistency of all files.

**Result: no false statement, and every proof was derived again without a gap. Not clean,
because two credits and one instruction were incomplete.**

| # | Finding | Decision and change |
|---|---|---|
| 1 | (B) Floccari and Fu (preprint, July 2026) already prove the Hodge conjecture for many mixed products of varieties of K3^[n] type, with the same reduction. The paper mentioned only their K3 surfaces | Confirmed in arXiv:2607.07528, versions 1 and 2, Theorem 13.2 and Corollary 13.4. Now credited in Sections 2 and 4, the ledger, CHANGES and RECOMMENDATION |
| 2 | (A) Floccari, Fu and Zhang, Theorem 3.1 and Proposition 3.2, have the diagonal formula and its decomposition for exactly the stable twisted objects used here | Confirmed. Credited at the start of the proof of Lemma 4 and in Section 2. Markman (2007), Proposition 24, added |
| 3 | (B) `README.md` listed too few Zenodo fields to change | Fixed |

Taste, adopted: Markman's lemma gives the equality in Chow groups; source for the
projective bundle in the case of stable objects; exact formula in Remark 5; wording of the
quotation in the notice; the summary of rStation paper 77; a link in the metadata; and
OpenAI's manuscript on CM abelian varieties is now named as an unchecked claim, because a
second reviewer asked for it. Taste, not adopted: another letter for the hypothesis A(a);
avoiding the word "published" because one source of case (c) and (d) is an arXiv paper (the
ledger says so, and the results do not depend on it).

## Round 4 (30 December 2026, finished before 17:48 EST)

Files: `paper.pdf` 2612aec2..., archive f394dfe1..., metadata abab802a...

**Reviewers and tasks.** Two new reviewers. (A) Attack all of the mathematics. (B) Check
every fact, credit and the consistency of all files.

**Result: clean for the three files to be posted.** Neither reviewer found an error or a
misleading statement in them. (A) derived the theorem, both lemmas, the corollary and all
special cases again. (B) checked the withdrawal at its source, all 25 references, every
cited theorem number, and rebuilt the paper from the archive with an identical PDF.
**The paper and the archive have not been changed since this round.** In the metadata
file, only the two local file paths were changed afterwards (see below).

(B) found one imprecise sentence, in `RECOMMENDATION.md`, which is not posted: the summary
of rStation paper 77 left out its condition on the ranks. I checked the post and added the
condition. In the same check I corrected my own list of places on GitHub that repeat the old
claim, and one pointer in `README.md`. These edits came after the round and were not
reviewed again.

Taste, logged and not adopted, so that the reviewed files stay final:

- cite Fulton and Harris next to Arapura for the invariant theory in case (d);
- cite de Cataldo and Migliorini for Hilbert schemes;
- references for three standard facts in the proof of Lemma 4;
- a direct proof that three CM surfaces have a Hodge group of dimension at most 4;
- other letters for some symbols;
- "was adapted in" for "was used in" in the notice on page 1;
- say that the posting on single moduli spaces also covers some of their powers;
- say that OpenAI's CM manuscript has a Lean formalization;
- old audits in the archive contain local folder paths, already public in version 1.

## Summary

Four rounds, nine reviewers. Round 1 found one false claim of novelty and one wrong
number. Rounds 2 and 3 found no false statement, but a missing step in a proof and missing
credits. Round 4 found nothing to change in the files to be posted.

## After the reviews, 17:56 EST

The local check of the deposit tool, which does not contact Zenodo, showed that the two file
paths in `zenodo-metadata-v2.json` were wrong: the tool reads them relative to that file. No
reviewer had tested this. Fixed; the check now passes. The metadata that Zenodo would show
is the same as in round 4. The files in `posting/` were written after the reviews and have
not been reviewed.
