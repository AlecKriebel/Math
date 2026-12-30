"""Symbolic checks for the local identities used in the paper.

All identities are checked for arbitrary smooth functions (undetermined
SymPy functions), not for particular examples.  Every check raises an
exception on failure, so running under "python -O" does not disable it.

Run:  python3 check_symbolic.py
"""
import itertools
import sympy as sp

COUNT = 0


def check(name, ok):
    global COUNT
    if not ok:
        raise SystemExit("FAILED: " + name)
    COUNT += 1
    print("ok  " + name)


# ---------------------------------------------------------------- forms
class Forms:
    """Exterior algebra on R^4 with a fixed list of coordinates."""

    def __init__(self, coords):
        self.X = coords
        self.n = len(coords)

    @staticmethod
    def _sort(key):
        key, sign = list(key), 1
        for i in range(len(key)):
            for j in range(i + 1, len(key)):
                if key[i] > key[j]:
                    sign = -sign
        return tuple(sorted(key)), sign

    def norm(self, terms):
        out = {}
        for key, c in terms:
            if len(set(key)) < len(key):
                continue
            k, s = self._sort(key)
            out[k] = out.get(k, 0) + s * c
        out = {k: sp.simplify(sp.expand(c)) for k, c in out.items()}
        return {k: c for k, c in out.items() if c != 0}

    def one(self, i):
        return {(i,): sp.Integer(1)}

    def add(self, *pairs):
        return self.norm([(k, c * w) for c, f in pairs for k, w in f.items()])

    def wedge(self, a, b):
        return self.norm([(k + l, c * d) for k, c in a.items() for l, d in b.items()])

    def d(self, a):
        return self.norm([((i,) + k, sp.diff(c, self.X[i]))
                          for k, c in a.items() for i in range(self.n)])

    def matrix(self, a):
        m = sp.zeros(self.n)
        for (i, j), c in a.items():
            m[i, j] += c
            m[j, i] -= c
        return m


def nijenhuis(J, X):
    """N(e_i,e_j) for J given by columns J e_i."""
    n = len(X)
    out = {}
    for i, j in itertools.combinations(range(n), 2):
        vec = []
        for k in range(n):
            v = 0
            for l in range(n):
                v += J[l, i] * sp.diff(J[k, j], X[l]) - J[l, j] * sp.diff(J[k, i], X[l])
                v -= J[k, l] * (sp.diff(J[l, j], X[i]) - sp.diff(J[l, i], X[j]))
            vec.append(sp.simplify(v))
        out[i, j] = vec
    return out


# =============================== Section 3: deformations inside a ball
u, v, x, t = sp.symbols("u v x t", real=True)
C = Forms((u, v, x, t))
du, dv, dx, dt = (C.one(i) for i in range(4))
R = sp.Function("R", real=True)(u, v, x, t)
al = C.add((1, C.wedge(du, dx)), (-1, C.wedge(dv, dt)))
be = C.add((1, C.wedge(du, dt)), (1, C.wedge(dv, dx)))
Om0 = C.wedge(C.add((1, du), (sp.I, dv)), C.add((1, dx), (sp.I, dt)))
check("Omega_0 = alpha + i beta", C.add((1, Om0), (-1, al), (-sp.I, be)) == {})
ga = C.add((u, al), (-v, be))
check("Re(zeta Omega_0) = u alpha - v beta",
      C.add((1, {key: sp.re(sp.expand((u + sp.I * v) * co)) for key, co in Om0.items()}), (-1, ga)) == {})
be_e = C.add((1, be), (1, C.d({(1,): R})))
ga_e = C.add((1, ga), (-1, C.d({(1,): R * v})))
check("alpha, beta_e, gamma_e are closed", C.d(al) == {} and C.d(be_e) == {} and C.d(ga_e) == {})
check("gamma_e = u alpha - v beta_e", C.add((1, ga_e), (-u, al), (v, be_e)) == {})
top = (0, 1, 2, 3)
Rx, Rt = sp.diff(R, x), sp.diff(R, t)
check("alpha^2 = 2 vol", C.wedge(al, al) == {top: 2})
check("alpha^beta_e = R_t vol", C.wedge(al, be_e) == {top: Rt})
check("beta_e^2 = 2(1-R_x) vol", sp.expand(C.wedge(be_e, be_e)[top] - 2 * (1 - Rx)) == 0)
s, D = Rt / 2, 1 - Rx - Rt**2 / 4
Bs = C.add((1, be_e), (-s, al))
MA, MB = C.matrix(al), C.matrix(Bs)
K = MA.inv() * MB
check("K = alpha^{-1}(beta_e - s alpha) satisfies K^2 = -D", sp.simplify(K * K + D * sp.eye(4)) == sp.zeros(4))
for name, form in (("alpha", al), ("beta_e", be_e), ("gamma_e", ga_e)):
    m = C.matrix(form)
    check(name + " is anti-invariant for K/sqrt(D)", sp.simplify(K.T * m * K + D * m) == sp.zeros(4))

# the (1,1)-part G of df2 ^ dv for a holomorphic function f = f1 + i f2;
# a + ib = f_zeta and c + id = f_xi are arbitrary
J0 = sp.Matrix([[0, -1, 0, 0], [1, 0, 0, 0], [0, 0, 0, -1], [0, 0, 1, 0]])
a_, b_, c_, d_ = sp.symbols("a b c d", real=True)
df2 = C.add((b_, du), (a_, dv), (d_, dx), (c_, dt))
M2 = C.matrix(C.wedge(df2, dv))
G11 = (M2 + J0.T * M2 * J0) / 2
dzeta, dxi = C.add((1, du), (sp.I, dv)), C.add((1, dx), (sp.I, dt))
dzetab = C.add((1, du), (-sp.I, dv))
half = C.wedge(C.add((a_ + sp.I * b_, dzeta), (c_ + sp.I * d_, dxi)), dzetab)
half = {key: sp.re(sp.expand(co)) / 2 for key, co in half.items()}
check("G = (1/2) Re(df ^ d zeta-bar)", sp.simplify(G11 - C.matrix(half)) == sp.zeros(4))
check("G = 0 exactly if f_xi = 0 and f_zeta is real",
      sp.solve([e for e in G11 if e != 0], [b_, c_, d_], dict=True) == [{b_: 0, c_: 0, d_: 0}]
      and G11.subs({b_: 0, c_: 0, d_: 0}) == sp.zeros(4))

# real (1,1)-forms: wedge with alpha, beta vanishes and the pairing is nondegenerate
ws = sp.symbols("w0:6")
Wm = sp.zeros(4)
for (i, j), sym in zip(itertools.combinations(range(4), 2), ws):
    Wm[i, j], Wm[j, i] = sym, -sym
sol = sp.solve(list(J0.T * Wm * J0 - Wm), ws, dict=True)[0]
W11 = Wm.subs(sol)
free = sorted(W11.free_symbols, key=str)
W11f = {(i, j): W11[i, j] for i, j in itertools.combinations(range(4), 2) if W11[i, j] != 0}
check("real (1,1)-forms have rank 4", len(free) == 4)
check("alpha^H = beta^H = 0 for H of type (1,1)", C.wedge(al, W11f) == {} and C.wedge(be, W11f) == {})
quad = C.wedge(W11f, W11f)[top]
check("the wedge pairing on (1,1)-forms is nondegenerate", sp.hessian(quad, free).det() != 0)

# phi = (i/2)(dbar - d')F is real and d phi = i d' dbar F has type (1,1)
F = sp.Function("F", real=True)(u, v, x, t)
dF = C.d({(): F})
row = sp.Matrix([[dF.get((i,), 0) for i in range(4)]])
phi_row = row * J0                       # dF o J0
phi1 = {(i,): phi_row[i] / 2 for i in range(4)}
d10 = (row - sp.I * row * J0) / 2         # d'F
d01 = (row + sp.I * row * J0) / 2         # dbar F
sign = sp.simplify(sp.I / 2 * (d01 - d10) + phi_row / 2)
check("(i/2)(dbar - d')F = -(1/2) dF o J0", sign == sp.zeros(1, 4))
dphi = C.matrix(C.d(phi1))
check("d phi has type (1,1)", sp.simplify(J0.T * dphi * J0 - dphi) == sp.zeros(4))

# the equation for P and Q
P, Q, f1_, f2_, r = (sp.Function(n, real=True)(u, v, x, t) for n in ("P", "Q", "f1", "f2", "r"))
eps = sp.Symbol("eps", real=True)
dP, dQ, dr, dF1, dF2 = (C.d({(): z}) for z in (P, Q, r, f1_, f2_))
b_eps = C.add((1, be), (eps, C.wedge(dr, dv)))
delta = C.add((f1_ + eps * P, al), (-(f2_ + eps * Q), b_eps))
lhs = C.add((1, C.wedge(dP, al)), (-1, C.wedge(dQ, be)))
rhs = C.add((1, C.wedge(dF2, C.wedge(dr, dv))), (eps, C.wedge(dQ, C.wedge(dr, dv))))
hol = C.add((1, C.wedge(dF1, al)), (-1, C.wedge(dF2, be)))   # d Re(f Omega_0) = 0
check("d delta = d Re(f Omega_0) + eps (lhs - rhs) of the equation for P, Q",
      C.add((1, C.d(delta)), (-1, hol), (-eps, lhs), (eps, rhs)) == {})
n1 = sum(co**2 for co in lhs.values())
n2 = sum(sp.diff(z, c)**2 for z in (P, Q) for c in (u, v, x, t))
cross = C.wedge(C.wedge(dP, dQ), C.add((1, C.wedge(du, dv)), (1, C.wedge(dx, dt))))
check("norm identity for dP^alpha - dQ^beta", sp.expand(n1 - n2 + 2 * cross[top]) == 0)

# integration by parts: df2^dr^dv^phi = r df2^dv^dphi - d(r df2^dv^phi), phi arbitrary
ph = {(i,): sp.Function("ph%d" % i, real=True)(u, v, x, t) for i in range(4)}
lhs3 = C.wedge(C.wedge(dF2, C.wedge(dr, dv)), ph)
rhs3 = C.add((r, C.wedge(C.wedge(dF2, dv), C.d(ph))),
             (-1, C.d(C.wedge(C.wedge({(): r}, C.wedge(dF2, dv)), ph))))
check("integration by parts for the pairing with phi", C.add((1, lhs3), (-1, rhs3)) == {})

# ======================================= Section 4: change of the modulus
# z = p + i q is the coordinate on the base, tau = h + i k
x, y, p, q = sp.symbols("x y p q", real=True)
A = Forms((x, y, p, q))
dx, dy, dp, dq = (A.one(i) for i in range(4))
h = sp.Function("h", real=True)(p, q)
k = sp.Function("k", positive=True)(p, q)
s_ = sp.Function("s", positive=True)(p, q)      # sigma = s dp^dq
tau = h + sp.I * k

# J is determined by i*theta = theta o J, theta = dx + tau dy, and dz = dp + i dq
J = sp.Matrix([
    [-h / k, -(h**2 + k**2) / k, 0, 0],
    [1 / k, h / k, 0, 0],
    [0, 0, 0, -1],
    [0, 0, 1, 0],
])
check("J_tau^2 = -1", sp.simplify(J * J + sp.eye(4)) == sp.zeros(4))
theta = sp.Matrix([[1, tau, 0, 0]])
check("theta = dx + tau dy is a (1,0)-form", sp.simplify(theta * J - sp.I * theta) == sp.zeros(1, 4))
dz_row = sp.Matrix([[0, 0, 1, sp.I]])
check("dz is a (1,0)-form", sp.simplify(dz_row * J - sp.I * dz_row) == sp.zeros(1, 4))

omega = A.matrix(A.add((1, A.wedge(dx, dy)), (s_, A.wedge(dp, dq))))
check("omega = dx^dy + sigma is J-invariant", sp.simplify(J.T * omega * J - omega) == sp.zeros(4))
g = sp.simplify(omega * J)  # g(X,Y) = omega(X,JY)
check("g = omega(.,J.) is symmetric", sp.simplify(g - g.T) == sp.zeros(4))
minors = [sp.simplify(g[:r, :r].det()) for r in range(1, 5)]
check("g is positive definite (leading minors 1/k, 1, s, s^2)", minors == [1 / k, 1, s_, s_**2])

# (4.2): d theta ^ theta ^ dz = -dx^dy^(dbar tau)^dz, by exterior algebra and by the Nijenhuis tensor
zbar = lambda F: (sp.diff(F, p) + sp.I * sp.diff(F, q)) / 2
th_, dz_, dzb_ = A.add((1, dx), (tau, dy)), A.add((1, dp), (sp.I, dq)), A.add((1, dp), (-sp.I, dq))
lhs = A.wedge(A.wedge(A.d(th_), th_), dz_)
rhs = A.wedge(A.wedge(dx, dy), A.wedge(A.add((zbar(tau), dzb_)), dz_))
check("d theta ^ theta ^ dz = -dx^dy^(dbar tau)^dz", A.add((1, lhs), (1, rhs)) == {})
N = nijenhuis(J, (x, y, p, q))
zero_if_hol = {sp.diff(h, q): -sp.diff(k, p), sp.diff(k, q): sp.diff(h, p)}  # Cauchy-Riemann
check("the Nijenhuis tensor vanishes when tau is holomorphic",
      all(sp.simplify(v.subs(zero_if_hol)) == 0 for vec in N.values() for v in vec))
v02 = N[(0, 2)]
ratio = sp.simplify(sum(theta[r] * v02[r] for r in range(4)) / zbar(tau))
check("theta(N(d_x,d_p)) = -(2i/k) tau_zbar, so N = 0 only where tau_zbar = 0",
      sp.simplify(ratio * k + 2 * sp.I) == 0)

# (4.4) and (4.5): d Re(phi theta ^ dz) = 0
P1, P2 = (sp.Function(n, real=True)(p, q) for n in ("P1", "P2"))
vphi = P1 + sp.I * P2
reform = lambda F: {key: sp.simplify(sp.re(sp.expand(c, complex=True))) for key, c in F.items()}
Phi = reform(A.wedge(th_, {(2,): vphi, (3,): sp.I * vphi}))    # Re(theta ^ phi dz)
PhiM = A.matrix(Phi)
check("Re(phi theta^dz) is anti-invariant", sp.simplify(J.T * PhiM * J + PhiM) == sp.zeros(4))
W = sp.zeros(4)
ws = sp.symbols("w0:6")
for (i, j), sym in zip(itertools.combinations(range(4), 2), ws):
    W[i, j], W[j, i] = sym, -sym
sols = sp.solve(list(J.T * W * J + W), ws, dict=True)[0]
check("the anti-invariant bundle has rank 2", len(ws) - len(sols) == 2)
dPhi = A.d(Phi)
tw = [(sp.diff(h, p) - sp.diff(k, q)) / 2, (sp.diff(k, p) + sp.diff(h, q)) / 2]    # tau_zbar
fw = [(sp.diff(P1, p) - sp.diff(P2, q)) / 2, (sp.diff(P2, p) + sp.diff(P1, q)) / 2]  # phi_zbar
e_re, e_im = fw[0] + (P1 * tw[1] + P2 * tw[0]) / k, fw[1]   # E = phi_zbar + Im(phi tau_zbar)/k
c_x = sp.simplify(dPhi.get((0, 2, 3), 0))
c_y = sp.simplify(dPhi.get((1, 2, 3), 0))
# -dx^da - dy^db: da = -2 Im(phi_zbar), db = -2 Im(tau phi_zbar + phi tau_zbar)
check("closedness: dx-component is 2 Im(E), E = phi_zbar + Im(phi tau_zbar)/k", sp.simplify(c_x - 2 * e_im) == 0)
check("closedness: dy-component is 2 Im(tau E)",
      sp.simplify(c_y - 2 * (h * e_im + k * e_re)) == 0)

# the (2,1)-part of d(phi theta^dz), for phi on the base: its wedge product with
# thetabar and dzbar.  The product with dzbar is zero.
thb_ = A.add((1, dx), (h - sp.I * k, dy))
dOm = A.d(A.wedge(A.add((vphi, th_)), dz_))
part = A.wedge(dOm, thb_)
unit = A.wedge(A.wedge(dzb_, A.wedge(th_, dz_)), thb_)
E21 = zbar(vphi) + zbar(tau) / (2 * sp.I * k) * vphi
check("the (2,1)-part of d(phi theta^dz) is (phi_zbar + phi tau_zbar/(2i Im tau)) dzbar^theta^dz",
      A.add((1, part), (-E21, unit)) == {} and A.wedge(dOm, dzb_) == {})

# ------------- Lemma 4.1: normal form of the Kaehler form (here tau = tau_0)
cc1, cc2 = (sp.Function(n, real=True)(p, q) for n in ("c1", "c2"))
c = cc1 + sp.I * cc2
AA = 2 * cc1 / k                                                         # lambda_1
BB = 2 * sp.re(sp.expand(c * sp.conjugate(tau), complex=True)) / k        # lambda_2
check("lambda_2 - tau lambda_1 = -2 i c", sp.simplify(sp.expand(BB - tau * AA + 2 * sp.I * c)) == 0)
q0bar = A.add((c / k, dx), (c * sp.conjugate(tau) / k, dy))
lam = {key: sp.simplify(2 * sp.re(sp.expand(co, complex=True))) for key, co in q0bar.items()}
check("2 Re(c thetabar/k) = lambda_1 dx + lambda_2 dy", A.add((1, lam), (-AA, dx), (-BB, dy)) == {})
dA, dB = A.d({(): AA}), A.d({(): BB})
lhs = A.add((1, A.wedge(dx, dy)), (1, A.d(lam)))
rhs = A.add((1, A.wedge(A.add((1, dx), (1, dB)), A.add((1, dy), (-1, dA)))), (1, A.wedge(dB, dA)))
check("dx^dy + d(lambda_1 dx + lambda_2 dy) = dx'^dy' + d lambda_2 ^ d lambda_1", A.add((1, lhs), (-1, rhs)) == {})

print("%d checks passed" % COUNT)
