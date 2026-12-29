"""Searches for FIXED_STATE.md: the functional F for all kinds of strategies.

On the maximally entangled state the script maximizes F over projective
measurements, for each pair of labels and with every choice of deterministic
settings, and over generalized measurements. It then maximizes over projective
strategies on all two-qubit states. These are local searches with random starts.
The first two maxima agree with the values derived in the note. The third shows
how far projective measurements get when the state is free.
"""
import itertools

import numpy as np
from scipy.optimize import minimize

ID = np.eye(2)
PAULI = np.array([[[0, 1], [1, 0]], [[0, -1j], [1j, 0]], [[1, 0], [0, -1]]])
PHI = np.array([1, 0, 0, 1]) / 2**0.5
rng = np.random.default_rng(1)


def observable(vector, sign=0):
    """A nontrivial +-1 observable, or the deterministic one with the given sign."""
    return sign * ID if sign else np.tensordot(vector / np.linalg.norm(vector), PAULI, 1)


def operator(A0, M, B0, B1):
    return (np.kron(A0, B0 + B1) + np.kron(M[0] - M[1] - M[2], B0 - B1) + 0.4 * np.kron(M[1] - M[2], B0 + B1))


def projective(x, labels, signs):
    A0, A1, B0, B1 = (observable(x[3 * i:3 * i + 3], signs[i]) for i in range(4))
    M = [np.zeros((2, 2))] * 3
    M[labels[0]], M[labels[1]] = (ID + A1) / 2, (ID - A1) / 2
    return operator(A0, M, B0, B1)


def generalized(x):
    v = x[9:15].reshape(3, 2) + 1j * x[15:21].reshape(3, 2)
    w, u = np.linalg.eigh(v.T @ v.conj())
    v = v @ (u @ np.diag(np.maximum(w, 1e-12) ** -0.5) @ u.conj().T).T
    return operator(observable(x[:3]), [np.outer(a, a.conj()) for a in v], observable(x[3:6]), observable(x[6:9]))


fixed = lambda bell: (PHI @ bell @ PHI).real
free = lambda bell: np.linalg.eigvalsh(bell)[-1]


def largest(value, build, size, starts):
    return max(-minimize(lambda x: -value(build(x)), rng.normal(size=size), method="BFGS").fun for _ in range(starts))


pairs, nontrivial = list(itertools.combinations(range(3), 2)), (0, 0, 0, 0)
print("maximally entangled state, projective, labels " + ", ".join(
    f"{a}{b}: {largest(fixed, lambda x: projective(x, (a, b), nontrivial), 12, 12):.6f}" for a, b in pairs))
print("maximally entangled state, projective, some deterministic setting: "
      f"{max(largest(fixed, lambda x: projective(x, p, s), 12, 2) for p in pairs for s in itertools.product((0, 1, -1), repeat=4) if any(s)):.6f}")
print(f"maximally entangled state, generalized: {largest(fixed, generalized, 21, 30):.6f}")
print(f"all two-qubit states, projective: {max(largest(free, lambda x: projective(x, p, nontrivial), 12, 12) for p in pairs):.6f}")
print(f"all two-qubit states, generalized: {largest(free, generalized, 21, 30):.6f}")
