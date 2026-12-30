"""Numerical count of closed anti-invariant forms on an elliptic surface
M -> CP^1 with chi(O_M) = n (for example E(n)) after the modulus tau of the
fibres has been changed to tau' over the unit disc.

By Section 4 of the paper the solutions of (4.4) give such forms.  They are
sections phi of a line bundle of degree n - 2 with

    phi_zbar + Im(phi tau'_zbar) / Im(tau') = 0   in the disc |z| < 1,
    phi_zbar = 0                                 outside it.

Outside the disc phi is a Laurent series with powers z^m, m <= n - 2, so phi
is characterised by its restriction to the disc together with the vanishing
of its boundary Fourier modes of order m > n - 2.  We discretise this real
linear problem in polynomials z^i zbar^j and count small singular values.
The expected number is 2 p_g = 2(n - 1).

Run:  python3 check_elliptic_numeric.py        (a few seconds)
"""
import numpy as np
from numpy.polynomial.legendre import leggauss


def run(n, N, tau0, bump):
    """n = chi(O_M); N = polynomial degree; tau' = tau0 + (1-|z|^2)^4 * bump."""
    nr, nt = N + 8, 2 * N + 24
    s, w = leggauss(nr)                       # s in [-1,1], r^2 = (1+s)/2
    r = np.sqrt((1 + s) / 2)
    th = 2 * np.pi * np.arange(nt) / nt
    Z = (r[:, None] * np.exp(1j * th)[None, :]).ravel()
    W = np.repeat(w / 4 * 2 * np.pi / nt, nt)  # dA = r dr dtheta = ds dtheta / 4
    R2 = np.abs(Z)**2
    t0, dt0 = tau0(Z)
    b, bz = bump(Z)                           # value and zbar-derivative
    tau = t0 + (1 - R2)**4 * b
    tzb = (1 - R2)**4 * bz - 4 * (1 - R2)**3 * Z * b
    assert tau.imag.min() > 0.05
    # orthonormal (Zernike) basis: angular mode m, radial Jacobi polynomials in r^2
    from scipy.special import eval_jacobi
    cols, dcols, modes, edge = [], [], [], []
    for m in range(-N, N + 1):
        am = abs(m)
        for l in range((N - am) // 2 + 1):
            nn = 2 * l + am
            c = np.sqrt((nn + 1) / np.pi)
            P = eval_jacobi(l, 0, am, 2 * R2 - 1)
            dP = (0 if l == 0 else (l + am + 1) / 2 * eval_jacobi(l - 1, 1, am + 1, 2 * R2 - 1)) * 2
            ang = Z**am if m >= 0 else np.conj(Z)**am
            f = c * P * ang
            df = c * dP * Z * ang             # d/dzbar of P(r^2) is P' z
            if m < 0:
                df = df + c * P * am * np.conj(Z)**(am - 1)
            cols.append(f)
            dcols.append(df)
            modes.append(m)
            edge.append(c * 1.0)              # P(1) = 1, value of the mode on |z| = 1
    F, DF = np.array(cols).T, np.array(dcols).T
    sq = np.sqrt(W)[:, None]
    # E(phi) = phi_zbar + Im(phi tau_zbar)/Im tau for phi = c_j f_j and phi = i c_j f_j
    rows = []
    for unit in (1, 1j):
        G = unit * F
        E = unit * DF + ((G * tzb[:, None]).imag / tau.imag[:, None])
        bc = np.zeros((N + 1 - (n - 1) if n - 1 <= N else 0, F.shape[1]), complex)
        for q, m in enumerate(range(n - 1, N + 1)):
            for j, mm in enumerate(modes):
                if mm == m:
                    bc[q, j] = unit * edge[j]
        A = np.vstack([sq * E, bc])
        rows.append(np.vstack([A.real, A.imag]))
    sv = np.linalg.svd(np.hstack(rows), compute_uv=False)[::-1]
    return sv


CASES = {
    "tau' = tau (integrable)": lambda Z: (0 * Z, 0 * Z),
    "tau' = tau + bump * (0.5 + 0.4i zbar)": lambda Z: (0.5 + 0.4j * np.conj(Z), 0.4j + 0 * Z),
    "tau' = tau + bump * (1.5 cos-type)": lambda Z: (1.5 * (Z + np.conj(Z)) + 0.8j, 1.5 + 0 * Z),
}
TAU0 = lambda Z: (2j + 0.3 * Z + 0.1 * Z**2, 0 * Z)

if __name__ == "__main__":
    bad = 0
    for n in (1, 2, 3, 4, 5):
        for name, bump in CASES.items():
            want = 2 * (n - 1)
            res = [run(n, N, TAU0, bump) for N in (14, 22)]
            small = [sv[want - 1] if want else 0.0 for sv in res]
            gap = [sv[want] for sv in res]
            ok = small[-1] < 1e-3 * gap[-1] and gap[-1] > 0.8 * gap[0] and small[-1] <= max(1e-10, small[0])
            bad += not ok
            print("n = %d  %-40s sigma_%d: %.1e -> %.1e   sigma_%d: %.3f -> %.3f   %s" % (
                n, name, want, small[0], small[1], want + 1, gap[0], gap[1], "ok" if ok else "UNCLEAR"))
    if bad:
        raise SystemExit("%d cases unclear" % bad)
    print("all cases agree with dim = 2 p_g = 2(n - 1)")
