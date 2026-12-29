"""Largest value of w*T + S found for projective qubit strategies of four parties.

T and S are the functionals of FOUR_PARTIES.md (script letters in Sec. XI of the paper).
Two methods: alternating maximization, which includes deterministic measurements, and a
direct search over the axes of rank-one projective measurements. Evidence, not proof.
"""
import numpy as np
from scipy.optimize import minimize

rng = np.random.default_rng(4)
PAULI = np.array([[[0, 1], [1, 0]], [[0, -1j], [1j, 0]], [[1, 0], [0, -1]]])
NAMES = ["A0", "A1", "B0", "B1", "C0", "C1", "D0", "D1"]


def functional(w, a, b):
    """Terms of w*T + S for M_a = (1 + A1)/2 and M_b = (1 - A1)/2; A1 = 1 and -1 are deterministic."""
    cos, sin = np.cos(2*np.pi*np.array([a, b])/3)/2, np.sin(2*np.pi*np.array([a, b])/3)/2**1.5
    return [(w, "B0 C0 D0"), (w, "B0 C0 D1"), (w, "A0 C1 D0"), (-w, "A0 C1 D1"),
            (cos[0] + cos[1], "B0 C0"), (cos[0] - cos[1], "A1 B0 C0"),
            (sin[0] + sin[1], "B1 C0 D0"), (-sin[0] - sin[1], "B1 C0 D1"),
            (sin[0] - sin[1], "A1 B1 C0 D0"), (sin[1] - sin[0], "A1 B1 C0 D1")]


def product(names, V):
    A, B, C, D = (next((V[n] for n in names if n[0] == party), np.eye(2)) for party in "ABCD")
    return np.kron(np.kron(A, B), np.kron(C, D))


def bell(terms, V):
    return sum(c*product(t.split(), V) for c, t in terms)


def sign(X):
    values, U = np.linalg.eigh(X + X.conj().T)
    return (U*np.where(values < 0, -1, 1)) @ U.conj().T


def alternating(terms):
    V, old = {n: sign(rng.normal(size=(2, 2)) + 1j*rng.normal(size=(2, 2))) for n in NAMES}, -np.inf
    while True:
        values, U = np.linalg.eigh(bell(terms, V))
        if values[-1] - old < 1e-10:
            return values[-1]
        old, psi = values[-1], U[:, -1]
        for n in NAMES:  # the best observable for the present state and the other observables
            side = lambda v: np.moveaxis(v.reshape(2, 2, 2, 2), "ABCD".index(n[0]), 0).reshape(2, 8)
            V[n] = sign(sum(c*side(product([m for m in t.split() if m != n], V) @ psi) @ side(psi).conj().T
                            for c, t in terms if n in t.split()))


def direct(terms):
    def negative(x):
        axes = x.reshape(8, 3)/np.linalg.norm(x.reshape(8, 3), axis=1, keepdims=True)
        return -np.linalg.eigvalsh(bell(terms, dict(zip(NAMES, np.tensordot(axes, PAULI, 1)))))[-1]
    return -minimize(negative, rng.normal(size=24), method="L-BFGS-B").fun


for w in (1, 1.5, 2, 3, 5):
    found = [max(method(functional(w, a, b)) for a, b in ((0, 1), (0, 2), (1, 2)) for _ in range(starts))
             for method, starts in ((alternating, 40), (direct, 6))]
    print(f"w = {w}: projective {found[0]:.6f} and {found[1]:.6f}, strategy of the paper {2**1.5*w + 1:.6f}")
