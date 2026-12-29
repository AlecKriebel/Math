"""White noise tolerated by the three-by-two inequality of Vertesi and Bene.

Their functional (Phys. Rev. A 82, 062115) is c I_CH + I_3 with a weight c > 0.
Alice's third measurement has three outcomes. For each c the script finds the
largest value of generalized and of projective measurements, first on the
maximally entangled state and then over all two-qubit states. The tolerated
noise is the weight p for which (1 - p) POVM + p NOISE equals the projective
value, where NOISE is the value of the same generalized measurements on 1/4.
The maxima come from local searches with random starts and are not proved.
"""
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.optimize import minimize

WEIGHTS = (4, 5, 6, 7, 7.5, 8, 8.5, 9, 10, 12, 20, 100)
ID, X, Y, Z = np.eye(2), np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]]), np.diag([1, -1])
PHI = np.array([1, 0, 0, 1]) / 2**0.5
SUPPORTS = ("01", "02", "12", "0", "1", "2")  # labels of a projective third measurement


def projector(theta, phi=0.0):
    return (ID + np.sin(theta) * (np.cos(phi) * X + np.sin(phi) * Y) + np.cos(theta) * Z) / 2


def third_measurement(kind, p):
    """Effects of the first two labels, for a POVM or for the labels in a support."""
    zero = np.zeros((2, 2))
    if kind == "povm":
        v = p[:6].reshape(3, 2) + 1j * p[6:12].reshape(3, 2)
        w, u = np.linalg.eigh(v.T @ v.conj())
        v = v @ (u @ np.diag(np.maximum(w, 1e-12) ** -0.5) @ u.conj().T).T
        return np.outer(v[0], v[0].conj()), np.outer(v[1], v[1].conj())
    q = projector(p[0], p[1])
    return {"01": (q, ID - q), "02": (q, zero), "12": (zero, q), "0": (ID, zero), "1": (zero, ID), "2": (zero, zero)}[kind]


def operator(c, fixed, kind, p):
    """Bell operator. Local unitaries fix B_0 along Z, and also A_0 if the state is free."""
    b0, b1 = projector(0), projector(p[0])
    a1 = projector(p[1], p[2])
    a0 = projector(p[3], p[4]) if fixed else projector(0)
    m0, m1 = third_measurement(kind, p[5:])
    return (c * (np.kron(a0, b0 + b1) + np.kron(a1, b0 - b1) - np.kron(a0, ID) - np.kron(ID, b0))
            + np.kron(m0, b0 + b1 - ID) + np.kron(m1, b0 - b1 - (1 - 2**-0.5) * ID))


def largest(c, fixed, kind, starts, rng):
    def loss(p):
        bell = operator(c, fixed, kind, p)
        return -((PHI @ bell @ PHI).real if fixed else np.linalg.eigvalsh(bell)[-1])

    size = 5 + (12 if kind == "povm" else 2)
    best = min((minimize(loss, 2 * rng.normal(size=size), method="BFGS") for _ in range(starts)), key=lambda r: r.fun)
    return -best.fun, np.trace(operator(c, fixed, kind, best.x)).real / 4


def row(c):
    text = f"c = {c:g}:"
    for fixed, name in ((True, "maximally entangled state"), (False, "all states")):
        rng = np.random.default_rng(1)
        povm, noise = largest(c, fixed, "povm", 20, rng)
        pvm = max(largest(c, fixed, kind, 8, rng)[0] for kind in SUPPORTS)
        text += f" {name}, POVM {povm:.6f}, PVM {pvm:.6f}, noise {100 * (povm - pvm) / (povm - noise):.3f}%;"
    return text.rstrip(";")


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        for text in pool.map(row, WEIGHTS):
            print(text, flush=True)
