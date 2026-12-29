"""Upper bound on w*T + S for projective qubit strategies of four parties.

T and S are the functionals of FOUR_PARTIES.md (script letters in Sec. XI of the paper).

A projective qubit measurement has at most two nonzero effects, M_a = (1 + A1)/2 and
M_b = (1 - A1)/2 for some pair of labels. Each party then has two observables with
eigenvalues +1 and -1 or equal to 1 or -1. By Jordan's lemma they can be taken as Z and
cos(t) Z + sin(t) X with 0 <= t <= pi, so one angle per party remains.

The angles are divided into cells. For t in [m - r, m + r] the vector (cos t, sin t) lies in
the triangle of the two end points and the point (cos m, sin m)/cos r, where the tangents at
the end points meet. The Bell operator is affine in the vector of each party, and the largest
eigenvalue is convex. So its maximum over the 81 combinations of corners bounds the cell.
Cells are divided until every bound is below the target. The eigenvalues are computed in
floating-point arithmetic, so this is a numerical bound, not an exact proof.
"""
from itertools import product
import numpy as np

I, Z, X = np.eye(2), np.diag([1., -1.]), np.array([[0., 1.], [1., 0.]])
CORNERS = np.array(list(product(range(3), repeat=4)))


def bell_operator(w, a, b):
    """Matrices and, for each, the components (party, Z or X) of the second observables that multiply it."""
    cos, sin = np.cos(2*np.pi*np.array([a, b])/3)/2, np.sin(2*np.pi*np.array([a, b])/3)/2**1.5
    terms = [(w, "B0 C0 D0"), (w, "B0 C0 D1"), (w, "A0 C1 D0"), (-w, "A0 C1 D1"),
             (cos[0] + cos[1], "B0 C0"), (cos[0] - cos[1], "A1 B0 C0"),
             (sin[0] + sin[1], "B1 C0 D0"), (-sin[0] - sin[1], "B1 C0 D1"),
             (sin[0] - sin[1], "A1 B1 C0 D0"), (sin[1] - sin[0], "A1 B1 C0 D1")]
    matrices, factors = [], []
    for weight, names in terms:
        first = {n[0]: Z for n in names.split() if n[1] == "0"}
        second = [n[0] for n in names.split() if n[1] == "1"]
        for parts in product((0, 1), repeat=len(second)):
            local = {**first, **{party: (Z, X)[k] for party, k in zip(second, parts)}}
            matrix = np.array([[weight]])
            for party in "ABCD":
                matrix = np.kron(matrix, local.get(party, I))
            matrices.append(matrix.ravel())
            factors.append([("ABCD".index(party), k) for party, k in zip(second, parts)])
    return np.array(matrices), factors


def largest(vectors, matrices, factors):
    """Largest eigenvalue for each choice of four vectors; shape (N, 4, 2)."""
    weights = np.ones((len(vectors), len(factors)))
    for j, factor in enumerate(factors):
        for party, k in factor:
            weights[:, j] *= vectors[:, party, k]
    return np.linalg.eigvalsh((weights @ matrices).reshape(-1, 16, 16))[:, -1]


def bound(w, a, b, target):
    operator = bell_operator(w, a, b)
    middle = (np.array(list(product(range(3), repeat=4))) + 0.5)*np.pi/3
    radius = np.full_like(middle, np.pi/6)
    cells, worst = 0, -np.inf
    while len(middle):
        unit = lambda t: np.stack([np.cos(t), np.sin(t)], -1)
        triangle = np.stack([unit(middle - radius), unit(middle + radius), unit(middle)/np.cos(radius)[..., None]], 2)
        values = largest(triangle[:, np.arange(4), CORNERS].reshape(-1, 4, 2), *operator).reshape(-1, 81)
        closed = values.max(1) < target
        cells, worst = cells + closed.sum(), max(worst, values.max(1)[closed].max(initial=-np.inf))
        assert cells + len(middle) < 200000, "target too low"
        middle, radius, values = middle[~closed], radius[~closed], values[~closed]
        # Halve the angle whose third corner raises the bound most, and otherwise the widest one.
        gain = [values[:, CORNERS[:, p] == 2].max(1) - values[:, CORNERS[:, p] < 2].max(1) for p in range(4)]
        split = (np.array(gain).T.reshape(-1, 4) + 1e-3*radius).argmax(1)
        row = np.arange(len(middle))
        radius[row, split] /= 2
        shift = np.zeros_like(radius)
        shift[row, split] = radius[row, split]
        middle, radius = np.concatenate([middle - shift, middle + shift]), np.concatenate([radius, radius])
    return cells, worst


for w, target in ((1.5, 5.24), (2, 6.611), (3, 9.415)):
    cells, worst = zip(*(bound(w, a, b, target) for a, b in ((0, 1), (0, 2), (1, 2))))
    print(f"w = {w}: projective at most {target} ({sum(cells)} cells, largest bound {max(worst):.6f}), "
          f"strategy of the paper {2**1.5*w + 1:.6f}")
