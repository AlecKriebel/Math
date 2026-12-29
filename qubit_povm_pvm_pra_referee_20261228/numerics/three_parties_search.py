"""Searches for THREE_PARTIES.md: the functional G for all kinds of strategies.

The script maximizes G over projective strategies on three qubits, for each pair of
labels of the first party's second measurement and with every choice of deterministic
settings, and over generalized measurements. These are local searches with random starts.
The proof in THREE_PARTIES.md does not use them. They show how close its bounds are to
the maxima. The tolerated white noise compares the best generalized strategy, on a mixture of
its state and the maximally mixed one, with the best projective strategy.
"""
import itertools

import numpy as np
from scipy.optimize import minimize

ID = np.eye(2)
PAULI = np.array([[[0, 1], [1, 0]], [[0, -1j], [1j, 0]], [[1, 0], [0, -1]]])
rng = np.random.default_rng(1)


def observable(vector, sign=0):
    """A nontrivial +-1 observable, or the deterministic one with the given sign."""
    return sign * ID if sign else np.tensordot(vector / np.linalg.norm(vector), PAULI, 1)


def operator(A0, E, B, C):
    """The Bell operator of G."""
    on = lambda a, b, c: np.kron(np.kron(a, b), c)
    plus, minus, difference = C[0] + C[1], C[0] - C[1], E[1] - E[2]
    return (on(A0, B[0], 2*ID - plus) + on(difference, B[1], 2*ID - plus) + on(5*A0, B[1], minus)
            - on(2*difference, B[0], minus) + on(7*(E[1] + E[2]), ID, plus) + on(2*E[0], ID, ID))


def projective(x, labels, signs):
    A0, A1, B0, B1, C0, C1 = (observable(x[3 * i:3 * i + 3], signs[i]) for i in range(6))
    E = [np.zeros((2, 2))] * 3
    E[labels[0]], E[labels[1]] = (ID + A1) / 2, (ID - A1) / 2
    return operator(A0, E, (B0, B1), (C0, C1))


def generalized(x):
    v = x[15:21].reshape(3, 2) + 1j * x[21:27].reshape(3, 2)
    w, u = np.linalg.eigh(v.T @ v.conj())
    v = v @ (u @ np.diag(np.maximum(w, 1e-12) ** -0.5) @ u.conj().T).T
    A0, B0, B1, C0, C1 = (observable(x[3 * i:3 * i + 3]) for i in range(5))
    return operator(A0, [np.outer(a, a.conj()) for a in v], (B0, B1), (C0, C1))


def search(build, size, starts):
    """The largest eigenvalue found, and its Bell operator."""
    value = lambda x: -np.linalg.eigvalsh(build(x))[-1]
    best = min((minimize(value, rng.normal(size=size), method="BFGS") for _ in range(starts)), key=lambda r: r.fun)
    return -best.fun, build(best.x)


pairs, nontrivial = list(itertools.combinations(range(3), 2)), (0,) * 6
maxima = [search(lambda x: projective(x, p, nontrivial), 18, 12)[0] for p in pairs]
print("projective, labels " + ", ".join(f"{a}{b}: {value:.6f}" for (a, b), value in zip(pairs, maxima)))
single = [tuple(s if i == k else 0 for i in range(6)) for k in range(6) for s in (1, -1)]
print("projective, at least one deterministic setting: "
      f"{max(search(lambda x: projective(x, p, s), 18, 4)[0] for p in pairs for s in single):.6f}")
print(f"local: {max(np.linalg.eigvalsh(projective(np.ones(18), p, s))[-1] for p in pairs for s in itertools.product((1, -1), repeat=6)):.6f}")
best, bell = search(generalized, 27, 20)
print(f"generalized: {best:.8f}, tolerated white noise {100 * (best - max(maxima)) / (best - np.trace(bell).real / 8):.3f}%")
