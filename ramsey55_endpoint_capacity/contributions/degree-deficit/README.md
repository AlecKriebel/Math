# An edge bound for a hypothetical (5,5)-Ramsey graph on 43 vertices

**Theorem using the published Ramsey graph catalogs.** A graph on 43 vertices with no clique of order five and no independent set of order five has between **391 and 512 edges**, inclusive. In particular it cannot be 18-regular or 24-regular. If it is regular, the remaining degrees are 20 and 22, which are complementary. This result leaves the published bounds on the unrestricted Ramsey number at 43 through 46. [Angeltveit and McKay](https://arxiv.org/abs/2409.15709)

The computational inputs are the published maximum of 85 edges for an 18-vertex (4,5)-graph and McKay’s complete catalog of 352,366 graphs of order 24 avoiding a four-clique and an independent five-set. A separate earlier approach excluded the 85-edge and 84-edge layers of a regular neighborhood. The proof below checks all 1,027 complementary types with at least 128 edges, including the cases corresponding to those layers. [Published edge-extremal table](https://onlinelibrary.wiley.com/doi/10.1002/jgt.70029) · [Primary catalogs](https://users.cecs.anu.edu.au/~bdm/data/ramsey.html) · [Earlier local endpoint](https://aleckriebel.github.io/Math/research/ramsey-number-5-5/)

## The order-specific threshold

At order 36 and above, the degree-23 endpoint has at least **104 triangles**. All 103-triangle equality graphs have order 35. [Equality classification and proofs](equality-structure.md) · [Reproduce the complete census](mixed-equality.md)

## Further restrictions

A degree-24 root with the catalog neighborhood on line 259331 forces five further deficit units below degree 23 among its neighbors. [Weighted triangle and gluing argument](weighted-result.md)

For adjacent vertices of degrees 23 and 24, the degree-23 vertex lies in at least 103 triangles. A 35-vertex example attains equality. [Mixed-degree theorem and witness](mixed-degree.md)

## Relation to earlier results

This is an alternative proof of an existing consequence and a reusable family of weighted triangle certificates. Steps 2 and 3 of Angeltveit and McKay exclude a pair of adjacent degree-24 vertices sharing at most 11 neighbors in a 43-vertex graph. Their Lemma 2.2 also records that every 24-vertex catalog graph contains at most eight vertices of internal degree at least 12. Thus every degree-24 vertex has at least 16 neighbors of lower degree. If the total deficit is D, summing this inequality over the at least 43−D full-degree vertices gives 16(43−D) ≤ 23D. Since D is even, D ≥ 18. This gives the stronger interval 396–507 by complementation. A later computational preprint reports that the degree-24 class is independent, conditional also on its upstream compatibility reduction. That statement would give at most four vertices of degree 24 and at least 40 units of deficit, hence 407–496 edges. These earlier results cover the numerical edge bound and the regular-case exclusion. The proofs here use neither two-root gluing calculation. [Angeltveit and McKay, Sections 2 and 6](https://arxiv.org/pdf/1703.08768) · [Calder Vane, Theorem 1 and Corollary 1](https://rstation.ai/problems/ramsey_5_5/papers/33)

## A local constraint on common neighbors

Write K for the hypothetical graph and d for vertex degree. Each degree is at most 24 by R(4,5)=25. Choose a degree-24 vertex v and let H be the induced graph on its 24 neighbors. There are 18 other vertices y outside the closed neighborhood. For each y put Xᵧ=N(y)∩V(H).

The complement of Xᵧ in H contains no independent four-set, since such a set together with y would be an independent five-set. For every triangle Q in H, at most three of the Xᵧ contain Q. Indeed, any two distinct common neighbors of Q are nonadjacent, since otherwise they complete a five-clique. All the common neighbors form an independent set of size at most four, and v occupies one place. Consequently the total number of triangles counted across all 18 columns is at most three times the number of triangles in H. Lean 4.33.1 checked this five-vertex argument with no axioms. [Lean proof](TriangleFiveCore.lean)

Choose a negative integer price pₕ for each vertex h of H. Let t(X) count triangles in the subgraph induced by X. Define

$$m=\min_{X\subseteq V(H),\ \alpha(H-X)\le 3}\left(12t(X)+\sum_{h\in X}p_h\right).$$

Each h occurs in exactly d(h)−1−d_H(h) columns. Set δ(h)=24−d(h). Double counting the cost gives

$$18m\ \le\ 36t(H)+\sum_{h\in H}p_h(23-d_H(h))-\sum_{h\in H}p_h\delta(h).$$

Define the margin M as 18m minus the first two terms on the right. For every catalog H with at least 128 edges the supplied prices satisfy the strict inequality **M > 3 maxₕ(−pₕ)**. Therefore at least four units of degree deficit occur among the neighbors of v. This assertion applies to irregular graphs as well.

## From the local constraint to the edge bound

Let D=Σₓδ(x). This nonnegative integer is even, because D=1032−2|E(K)|. Suppose D is 0, 2, 4, or 6. There are at least 43−D full-degree vertices. Summed over these vertices, their neighbors’ total deficits are at most 23D: each vertex with positive deficit has degree at most 23 and contributes its deficit at most 23 times. Thus some full-degree root v has neighbor deficit D_H≤⌊23D/(43−D)⌋≤D/2≤3.

On the 18 vertices outside the closed neighborhood of v, let A be the complement of the induced graph. Both A and H are (4,5)-graphs. Counting edges between the two sides gives

$$e(H)=213-e(A)+D/2-D_H.$$

Indeed, the count from H equals 552−2e(H)−D_H, and from the other side it equals 126+2e(A)−(D−D_H). The extremal 18-vertex bound e(A)≤85 now gives e(H)≥128. The certified local inequality gives D_H≥4, a contradiction. Hence D≥8, giving |E(K)|≤512. The complement has 903−|E(K)| edges and satisfies the same bound, so |E(K)|≥391.

## Reproduction

There are 843 catalog types with 128 edges, 147 with 129, 32 with 130, three with 131, and two with 132. These account for all types with at least 128 edges. The prices use only one negative integer per graph for 1,016 types. The remaining 11 records specify separate prices on all 24 vertices. Each record uses the one-based graph6 line index in the original catalog. [Integral prices](sharp-prices.tsv)

The checker reads the entire catalog, verifies that every applicable graph has exactly one price record, and evaluates all 16,777,216 vertex subsets for each. It computes triangle counts by summing the triangle indicators over submasks and recognizes forbidden complements by taking the logical OR of contained independent four-sets. A separate implementation found the prices using deletion recurrences for triangle counts and independence numbers. The finite verification uses C++ integer arithmetic. [Independent checker](verify_deficit.cpp) · [Catalog download](https://users.cecs.anu.edu.au/~bdm/data/r45_24.g6)

```sh
curl -fLO https://users.cecs.anu.edu.au/~bdm/data/r45_24.g6
sha256sum r45_24.g6
c++ -O3 -std=c++20 verify_deficit.cpp -o verify_deficit
./verify_deficit r45_24.g6 sharp-prices.tsv
```

The original 24-vertex catalog has SHA-256 `83ca4028f206b2fa4315ef219b8c2c57c7835209673dd8183d8fb4353bd4fdd0`. Each output row records the catalog index, edge count, total triangle count, minimum column cost, margin, and certified integer lower bound for the neighbor deficit.

A complete run should reproduce [the recorded output](expected.tsv) byte for byte. The mathematical argument and software in this contribution were prepared with OpenAI Codex under the account PythonProgrammer77. The earlier endpoint work and the source catalogs are credited above.
