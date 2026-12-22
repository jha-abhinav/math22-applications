#!/usr/bin/env python3
"""Independent SymPy derivation of every checked answer.

Each derivation starts from the model in the problem (not from the expected string) and is
compared with the expected string as the site's answer checker would read it. Sanity checks
(model values against published values) are asserted too.
"""
import sys, re
from pathlib import Path
from sympy import (symbols, sqrt, pi, exp, log, sin, cos, tan, asin, acos, atan, Rational as Q, Matrix,
                   diff, integrate, solve, oo, N, simplify, sympify, nsimplify)

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "content"))
from importlib import import_module
from common import numbered  # noqa: E402

x, y, z, r, th, s, t = symbols("x y z r theta s t", real=True)
deg = pi / 180
def np_ok(quoted, exact, tol):
    """Are the rounded numbers quoted in the prose within tol of the exact ones?"""
    return all(abs(float(a) - float(b)) <= tol for a, b in zip(quoted, exact, strict=True))
known = {}  # results that the derivations below build on
D = {}  # id -> derived value (number, list, or choice index)

# ---------------------------------------------------------------- Week 2
L, Hc = 1740, 744
d = Matrix([sqrt(L**2 - Hc**2), Hc]); i_ = Matrix([1, 0])
known["w02-p1-a"] = acos(d.dot(i_) / d.norm()) / deg
m = 136 * 75; g = Q(981, 100); W = Matrix([0, -m * g]); u = Matrix([1, Q(11, 10)]); u = u / u.norm()
known["w02-p1-b"] = W.dot(-u) / 1000
known["w02-p1-c"] = W.dot(d) / 10**6
assert abs(N(atan(Q(11, 10)) / deg) - 47.73) < 0.01  # published 47.73 degrees
Pp, Qp, Rp = Matrix([0, 0, 2]), Matrix([Q(16, 10), 0, 2]), Matrix([0, -Q(9, 10), Q(16, 10)])
Nn = (Rp - Pp).cross(Qp - Pp)
assert Nn[2] > 0
known["w02-p2-a"] = Nn.norm()
alpha = (90 - Q(369583, 10000) + Q(2344, 100)) * deg
sv = Matrix([0, -cos(alpha), sin(alpha)])
known["w02-p2-b"] = acos(Nn.dot(sv) / Nn.norm()) / deg
known["w02-p2-c"] = 1000 * Nn.dot(sv)
assert abs(N(known["w02-p2-a"]) - N(Q(16, 10) * sqrt(Q(97, 100)))) < 1e-12  # rectangle check
inc = Q(516, 10) * deg; Re = 6371; nrm = Matrix([0, -sin(inc), cos(inc)])
def place(phi, lam): return Re * Matrix([cos(phi) * cos(lam), cos(phi) * sin(lam), sin(phi)])
known["w02-p3-a"] = abs(place(Q(456, 10) * deg, 0).dot(nrm))
lam = symbols("lam")
sol = [v for v in solve(place(Q(456, 10) * deg, lam).dot(nrm), lam) if 0 < N(v) < N(pi / 2)]
known["w02-p3-b"] = sol[0] / deg
f60 = place(pi / 3, lam).dot(nrm)
crit = solve(diff(f60, lam), lam)
known["w02-p3-c"] = min(abs(N(f60.subs(lam, c))) for c in crit + [0, pi / 2])
assert abs(N(known["w02-p3-c"]) - N(Re * sin(pi / 3 - inc))) < 1e-9
# -- steps, week 2
D["w02-p1-s1"] = [d[0], known["w02-p1-a"]]
D["w02-p1-s2"] = u.T
D["w02-p1-s3a"] = [m*g/1000, known["w02-p1-b"]]; D["w02-p1-s3b"] = 1
D["w02-p1-s4a"] = [known["w02-p1-c"]]; D["w02-p1-s4b"] = 2
D["w02-p2-s1"] = Matrix.vstack((Qp - Pp).T, (Rp - Pp).T); assert (Qp - Pp).dot(Rp - Pp) == 0
D["w02-p2-s2a"] = Nn.T; D["w02-p2-s2b"] = 2; assert (Qp - Pp).cross(Rp - Pp)[2] < 0
D["w02-p2-s3a"] = [alpha/deg]; D["w02-p2-s3b"] = sv.T
D["w02-p2-s4"] = [known["w02-p2-b"], known["w02-p2-c"]]; assert abs(N(cos(known["w02-p2-b"]*deg)) - 0.983) < 0.001
dec = 90 - Q(369583, 10000) - Q(2344, 100); D["w02-p2-s5"] = [dec, 90 - dec]
assert np_ok([24.0], [N(acos(Nn[2]/Nn.norm())/deg)], 0.05)
D["w02-p3-s1"] = Matrix([1, 0, 0]).cross(Matrix([0, cos(inc), sin(inc)])).T; assert D["w02-p3-s1"].T == nrm
D["w02-p3-s2a"] = [known["w02-p3-a"]]; D["w02-p3-s2b"] = 1
D["w02-p3-s3"] = [known["w02-p3-b"]]
D["w02-p3-s4a"] = [known["w02-p3-c"]]; D["w02-p3-s4b"] = 1
# -- end steps

# ---------------------------------------------------------------- Week 3
h, w = symbols("h w", positive=True); B = w / h**2
known["w03-p1-a"] = B.subs({h: Q(175, 100), w: 70})
known["w03-p1-b"] = solve(B.subs(h, Q(18, 10)) - 25, w)[0]
known["w03-p1-c"] = solve(B.subs(h, Q(16, 10)) - 25, w)[0] - solve(B.subs(h, Q(16, 10)) - Q(185, 10), w)[0]
fuji = 3776 * exp(-r / 7)
rad = lambda c: solve(fuji - c, r)[0]
known["w03-p2-a"] = rad(2400)
known["w03-p2-b"] = rad(2000) - rad(3000)
known["w03-p2-c"] = (3776 - 2305) / rad(2305)
assert N(rad(1440)) < 10.5 and N(rad(2400)) < 4.3 and N(rad(2305)) < 6.8  # horizontal < trail length
R_, N_ = symbols("R N", nonnegative=True); ndvi = (N_ - R_) / (N_ + R_)
known["w03-p3-a"] = ndvi.subs({N_: Q(45, 100), R_: Q(5, 100)})
k = symbols("k"); known["w03-p3-b"] = solve(ndvi.subs(N_, k * R_) - Q(6, 10), k)[0]
paths = {simplify(ndvi.subs(N_, kk * R_)) for kk in (0, 1, 4)}
known["w03-p3-c"] = 3 if len(paths) > 1 else None
# -- steps, week 3
hh = symbols("h", positive=True)
D["w03-p1-s1"] = [known["w03-p1-a"]]
D["w03-p1-s2"] = [solve(B - 25, w)[0], known["w03-p1-b"]]
D["w03-p1-s3"] = [B.subs({h: Q(16, 10), w: 70}), B.subs({h: Q(18, 10), w: 70})]
band = lambda hv: solve(B.subs(h, hv) - 25, w)[0] - solve(B.subs(h, hv) - Q(185, 10), w)[0]
D["w03-p1-s4a"] = [band(Q(16, 10)), band(Q(19, 10))]; D["w03-p1-s4b"] = 1
D["w03-p1-s5"] = 2
cc = symbols("c", positive=True)
D["w03-p2-s1"] = [solve(fuji - cc, r)[0], known["w03-p2-a"]]
D["w03-p2-s2a"] = [rad(2000) - rad(3000), rad(1000) - rad(2000)]; D["w03-p2-s2b"] = 1
D["w03-p2-s3a"] = [known["w03-p2-c"]]; D["w03-p2-s3b"] = 1; assert np_ok([216], [Q(1471*10, 68)], 0.5)
D["w03-p2-s4"] = 1
nd = lambda R0, N0: ndvi.subs({R_: R0, N_: N0})
D["w03-p3-s1"] = [known["w03-p3-a"]]
D["w03-p3-s2"] = [known["w03-p3-b"], solve(ndvi.subs(N_, k*R_), k)[0]]
D["w03-p3-s3a"] = [simplify(ndvi.subs(N_, kk*R_)) for kk in (1, 4, 0)]; D["w03-p3-s3b"] = 3
D["w03-p3-s4"] = 1
e3 = Q(5, 1000); D["w03-p3-s5a"] = [nd(Q(1, 100), Q(2, 100)), nd(Q(1, 100) + e3, Q(2, 100) - e3), nd(Q(5, 100) + e3, Q(45, 100) - e3)]
D["w03-p3-s5b"] = 2
# -- end steps

# ---------------------------------------------------------------- Week 4
T, V = symbols("T V", positive=True)
WC = Q(1312, 100) + Q(6215, 10000) * T - Q(1137, 100) * V**Q(16, 100) + Q(3965, 10000) * T * V**Q(16, 100)
st = {T: -20, V: 30}
known["w04-p1-a"] = diff(WC, T).subs(st)
known["w04-p1-b"] = diff(WC, V).subs(st)
chart = {20: -30, 30: -33, 40: -34}
for vv, val in chart.items():
    assert round(N(WC.subs({T: -20, V: vv}))) == val, (vv, val)  # formula reproduces the published chart
known["w04-p1-c"] = Q(chart[40] - chart[20], 20)
Tm, Sm, Dm = symbols("T S D")
c = (Q(144896, 100) + Q(4591, 1000) * Tm - Q(5304, 10**5) * Tm**2 + Q(2374, 10**7) * Tm**3 + Q(134, 100) * (Sm - 35)
     + Q(163, 10**4) * Dm + Q(1675, 10**10) * Dm**2 - Q(1025, 10**5) * Tm * (Sm - 35) - Q(7139, 10**16) * Tm * Dm**3)
st = {Tm: 10, Sm: 35, Dm: 1000}
known["w04-p2-a"] = diff(c, Tm).subs(st); known["w04-p2-b"] = diff(c, Dm).subs(st); known["w04-p2-c"] = diff(c, Tm, 2).subs(st)
assert diff(c, Tm, Sm) == diff(c, Sm, Tm)
Rg = Q(8314462618, 10**9) / Q(101325, 1000); a_ = Q(3592, 1000); b_ = Q(4267, 100000)
Vv, Tv = symbols("Vv Tv", positive=True)
Pv = Rg * Tv / (Vv - b_) - a_ / Vv**2
st = {Vv: Q(2, 10), Tv: Q(34315, 100)}
known["w04-p3-a"] = diff(Pv, Tv).subs(st); known["w04-p3-b"] = diff(Pv, Vv).subs(st)
cs = solve([diff(Pv, Vv), diff(Pv, Vv, 2)], [Vv, Tv], dict=True)
cs = [q for q in cs if N(q[Vv]) > N(b_)]
known["w04-p3-c"] = cs[0][Tv]
assert abs(N(cs[0][Vv] - 3 * b_)) < 1e-12 and abs(N(known["w04-p3-c"]) - 304.18) < 1  # vs NIST 304.18 K
assert simplify(diff(Pv, Tv, Vv) - diff(Pv, Vv, Tv)) == 0
# -- steps, week 4
tl, vl = symbols("t v", positive=True); WCl = WC.subs({T: tl, V: vl}); p4 = {tl: -20, vl: 30}
D["w04-p1-s1"] = [WCl.subs(p4)]
D["w04-p1-s2"] = [diff(WCl, tl), known["w04-p1-a"]]
D["w04-p1-s3"] = [known["w04-p1-b"]]
D["w04-p1-s4a"] = [known["w04-p1-c"]]; D["w04-p1-s4b"] = 1
assert np_ok([-0.183], [N((WCl.subs({tl: -20, vl: 40}) - WCl.subs({tl: -20, vl: 20}))/20)], 5e-4)
D["w04-p1-s5a"] = [-known["w04-p1-a"]/known["w04-p1-b"]]; D["w04-p1-s5b"] = 2; assert N(diff(WCl, vl, 2).subs(p4)) > 0
pc = {Tm: 10, Sm: 35, Dm: 1000}; cT, cD = diff(c, Tm).subs(pc), diff(c, Dm).subs(pc)
D["w04-p2-s1"] = [c.subs(pc)]; D["w04-p2-s2"] = [cT]; D["w04-p2-s3"] = [cD, cT/cD]
D["w04-p2-s4a"] = [known["w04-p2-c"]]; D["w04-p2-s4b"] = 1
D["w04-p2-s5a"] = [-cT + 100*cD, 100*cD]; D["w04-p2-s5b"] = 1; assert -cT + 100*cD < 0 < cD
R4 = Q("0.0820574"); assert abs(N(R4 - Rg)) < 1e-7
P4 = R4*tl/(vl - b_) - a_/vl**2; p4 = {vl: Q(2, 10), tl: Q(34315, 100)}
D["w04-p3-s1"] = [P4.subs(p4)]
D["w04-p3-s2"] = [diff(P4, tl), diff(P4, tl).subs(p4)]
D["w04-p3-s3a"] = [diff(P4, vl).subs(p4)]; D["w04-p3-s3b"] = 1
D["w04-p3-s4"] = [diff(P4, tl, vl).subs(p4), diff(P4, vl, tl).subs(p4)]
crit4 = [q for q in solve([diff(P4, vl), diff(P4, vl, 2)], [vl, tl], dict=True) if q[vl] > b_]
D["w04-p3-s5"] = [crit4[0][vl], crit4[0][tl]]; assert abs(crit4[0][tl] - Q(30418, 100)) < 1 and crit4[0][vl] == 3*b_
# -- end steps

# ---------------------------------------------------------------- Week 5
dd, hh = symbols("d h", positive=True); V0 = Q(14866, 10); d0, h0 = Q(111, 10), Q(838, 10)
F = V0 / (pi / 4 * d0**2 * h0); Vol = F * pi / 4 * dd**2 * hh
Lin = V0 + diff(Vol, dd).subs({dd: d0, hh: h0}) * (11 - d0) + diff(Vol, hh).subs({dd: d0, hh: h0}) * (85 - h0)
known["w05-p1-a"] = Lin
known["w05-p1-b"] = diff(Vol, dd).subs({dd: d0, hh: h0}) * Q(1, 100) * d0 + diff(Vol, hh).subs({dd: d0, hh: h0}) * Q(1, 100) * h0
oak = pi * Q(15, 10)**2 * 60 * Q(3048, 10000)**3
known["w05-p1-c"] = 100 * oak / diff(Vol, dd).subs({dd: d0, hh: h0})
Lp, Tp = symbols("L T_p", positive=True); gL = 4 * pi**2 * Lp / Tp**2
known["w05-p2-a"] = gL.subs({Lp: 67, Tp: Q(165, 10)})
known["w05-p2-b"] = gL.subs({Lp: 67, Tp: Q(165, 10)}) + diff(gL, Tp).subs({Lp: 67, Tp: Q(165, 10)}) * Q(-8, 100)
known["w05-p2-c"] = 100 * (abs(diff(gL, Lp) / gL).subs({Lp: 67, Tp: Q(165, 10)}) * Q(5, 10)
                       + abs(diff(gL, Tp) / gL).subs({Lp: 67, Tp: Q(165, 10)}) * Q(5, 100))
hgt = symbols("hgt"); tmin = symbols("tmin")
Tair = Q(1504, 100) - Q(649, 100000) * hgt
pair = Q(10129, 100) * ((Tair + Q(2731, 10)) / Q(28808, 100))**Q(5256, 1000)
H_of_t = 300 * tmin
known["w05-p3-a"] = diff(Tair.subs(hgt, H_of_t), tmin)
known["w05-p3-b"] = diff(pair.subs(hgt, H_of_t), tmin).subs(tmin, 0)
Vb0 = pi / 6 * Q(15, 10)**3
Vbal = Vb0 * (Tair + Q(2731, 10)) / (Q(1504, 100) + Q(2731, 10)) * pair.subs(hgt, 0) / pair
known["w05-p3-c"] = diff(Vbal.subs(hgt, H_of_t), tmin).subs(tmin, 0)
# -- steps, week 5
vd, vh = [diff(Vol, q_).subs({dd: d0, hh: h0}) for q_ in (dd, hh)]
D["w05-p1-s1"] = [pi/4*d0**2*h0, F]; D["w05-p1-s2"] = [vd, vh]
D["w05-p1-s3"] = [vd*(11 - d0), vh*(85 - h0), known["w05-p1-a"]]; assert np_ok([1480.8], [N(Vol.subs({dd: 11, hh: 85}))], 0.05)
D["w05-p1-s4a"] = [100*known["w05-p1-b"]/V0, known["w05-p1-b"]]; D["w05-p1-s4b"] = 1
D["w05-p1-s5"] = [oak, known["w05-p1-c"]]
pp = {Lp: 67, Tp: Q(165, 10)}
D["w05-p2-s1"] = [known["w05-p2-a"]]; D["w05-p2-s2"] = [diff(gL, Tp).subs(pp), known["w05-p2-b"]]
part = lambda v_, e_: 100*abs(diff(gL, v_)/gL).subs(pp)*e_
D["w05-p2-s3"] = [part(Lp, Q(1, 2)), part(Tp, Q(5, 100)), known["w05-p2-c"]]
D["w05-p2-s4a"] = [100*(1 - known["w05-p2-a"]/Q(982, 100))]; D["w05-p2-s4b"] = 1
D["w05-p2-s5a"] = [part(Lp, Q(1, 2)) + part(Tp, Q(5, 1000))]; D["w05-p2-s5b"] = 2
D["w05-p3-s1"] = [known["w05-p3-a"]]
D["w05-p3-s2"] = [known["w05-p3-b"]/known["w05-p3-a"], known["w05-p3-b"]]
assert np_ok([1.767, 101.40, -3.601], [N(Vb0), N(pair.subs(hgt, 0)), N(known["w05-p3-b"])], 5e-3)
cool, press = Q("1.767")/Q("288.14")*known["w05-p3-a"], Q("1.767")/Q("101.40")*Q("3.601")
D["w05-p3-s3a"] = [cool, press, cool + press]; D["w05-p3-s3b"] = 2; assert abs(N(cool + press - known["w05-p3-c"])) < 1e-4
T11 = Tair.subs(hgt, 11000); p11 = pair.subs(hgt, 11000)
D["w05-p3-s4a"] = [T11, p11, Q(3, 2)*((T11 + Q(2731, 10))/Q("288.14")*Q("101.40")/p11)**Q(1, 3)]; D["w05-p3-s4b"] = 2
# -- end steps

# ---------------------------------------------------------------- Week 6
hT = 400 + 2118 * exp(-(x**2 + y**2) / 8)
gT = [diff(hT, x).subs({x: 1, y: 2}), diff(hT, y).subs({x: 1, y: 2})]
known["w06-p1-a"] = gT
known["w06-p1-b"] = Matrix(gT).dot(Matrix([-1, 0]))
known["w06-p1-c"] = atan(Matrix(gT).norm() / 1000) / deg
pT = 1010 - 140 * exp(-(x**2 + y**2) / 2500)
gp = [diff(pT, x).subs({x: 40, y: 30}), diff(pT, y).subs({x: 40, y: 30})]
known["w06-p2-a"] = gp; known["w06-p2-b"] = Matrix(gp).dot(Matrix([-1, 0]))
known["w06-p2-c"] = Matrix(gp).norm() * Q(1, 10) / Q(115, 100)  # hPa/km -> Pa/m, then / rho
assert pT.subs({x: 0, y: 0}) == 870  # published central pressure
Tc_ = 27 + 2 * x + Q(3, 10) * y**2
gE = [diff(Tc_, x).subs({x: Q(3, 2), y: 1}), diff(Tc_, y).subs({x: Q(3, 2), y: 1})]
known["w06-p3-a"] = gE
vel = Q(3, 100) * Matrix([cos(pi / 3), sin(pi / 3)])
known["w06-p3-b"] = Matrix(gE).dot(vel)
known["w06-p3-c"] = Q(3, 100) * Matrix(gE).norm()
assert abs(N(known["w06-p3-c"]) - 0.06) < 0.005  # published "at most 0.06 C/s"
# -- steps, week 6
gM6 = Matrix(gT); D["w06-p1-s1"] = gM6.T
D["w06-p1-s2"] = [gM6.norm(), known["w06-p1-c"]]
D["w06-p1-s3"] = [known["w06-p1-b"]]
a6 = symbols("a6"); D["w06-p1-s4a"] = [solve(gM6.dot(Matrix([a6, -1])), a6)[0]]; D["w06-p1-s4b"] = 1
D["w06-p1-s5"] = [acos(300/gM6.norm())/deg]
assert np_ok([2518, 1534], [N(hT.subs({x: 0, y: 0})), N(hT.subs({x: 1, y: 2}))], 0.6)
gP6 = Matrix(gp); D["w06-p2-s1"] = gP6.T
D["w06-p2-s2"] = [known["w06-p2-b"], 20*known["w06-p2-b"]]
D["w06-p2-s3a"] = (-gP6/gP6.norm()).applyfunc(simplify).T; D["w06-p2-s3b"] = [-gP6.norm()]
D["w06-p2-s4a"] = [known["w06-p2-c"]]; D["w06-p2-s4b"] = 1
D["w06-p2-s5a"] = [sqrt(50000*known["w06-p2-c"])]; D["w06-p2-s5b"] = 1
D["w06-p3-s1"] = Matrix(gE).T
D["w06-p3-s2"] = [known["w06-p3-b"]]
th6 = atan(gE[1]/gE[0]); D["w06-p3-s3"] = [known["w06-p3-c"], th6/deg]
D["w06-p3-s4"] = [90 + th6/deg]
assert abs(N(Matrix(gE).dot(Matrix([cos(pi/2 + th6), sin(pi/2 + th6)])))) < 1e-12
D["w06-p3-s5"] = 1
# -- end steps

# ---------------------------------------------------------------- Week 7
ts = [0, 5, 10, 15, 20]; Cs = [Q(36896, 100), Q(37898, 100), Q(38876, 100), Q(39965, 100), Q(41244, 100)]
mm, bb = symbols("m b"); E = sum((mm * ti + bb - ci)**2 for ti, ci in zip(ts, Cs))
so = solve([diff(E, mm), diff(E, bb)], [mm, bb])
assert diff(E, mm, 2) * diff(E, bb, 2) - diff(E, mm, bb)**2 > 0 and diff(E, mm, 2) > 0
known["w07-p1-a"] = so[mm]; known["w07-p1-b"] = so[bb]; known["w07-p1-c"] = so[mm] * 25 + so[bb]
fS = Q(2021, 1000) + Q(2186, 1000) * (2 * x**2 - x**4) - Q(3, 2) * y**2
crS = solve([diff(fS, x), diff(fS, y)], [x, y], dict=True)
assert sorted(float(q[x]) for q in crS) == [-1.0, 0.0, 1.0]
DD = diff(fS, x, 2) * diff(fS, y, 2) - diff(fS, x, y)**2
known["w07-p2-a"] = DD.subs({x: 0, y: 0}); known["w07-p2-b"] = DD.subs({x: 1, y: 0})
assert known["w07-p2-a"] < 0 and known["w07-p2-b"] > 0 and diff(fS, x, 2).subs(x, 1) < 0
xi = [q for q in solve(diff(fS, x, 2), x) if 0 < N(q) < 1][0]
known["w07-p2-c"] = diff(fS, x).subs({x: xi, y: 0}) * 1000 / 20
assert fS.subs({x: 1, y: 0}) == Q(4207, 1000) and fS.subs({x: 0, y: 0}) == Q(2021, 1000)
yy, ms = symbols("yy ms", positive=True); A = (40 + 2 * 30) * 30
Pw = A / yy - ms * yy + 2 * yy * sqrt(1 + ms**2)
cr = solve([diff(Pw, ms), diff(Pw, yy)], [ms, yy], dict=True)[0]
known["w07-p3-a"] = Pw.subs(cr)
# closed region [25,35] x [2, 12/5]: no interior critical point; check all four edges
assert not (2 <= N(cr[ms]) <= 2.4)
cands = []
for mv in (2, Q(12, 5)):
    e = Pw.subs(ms, mv); cands += [e.subs(yy, 25), e.subs(yy, 35)]
    cands += [e.subs(yy, q) for q in solve(diff(e, yy), yy) if 25 <= N(q) <= 35]
for yv in (25, 35):
    e = Pw.subs(yy, yv); cands += [e.subs(ms, q) for q in solve(diff(e, ms), ms) if 2 <= N(q) <= 2.4]
vals = sorted(cands, key=lambda q: N(q))
known["w07-p3-b"] = vals[0]; known["w07-p3-c"] = vals[-1]
for yv in (25, 35):
    for mv in (2, Q(12, 5)):
        assert A / yv - mv * yv > 0  # bottom width stays positive on R
# -- steps, week 7
E0 = E.subs({mm: 2, bb: 370}); D["w07-p1-s1"] = [2*20 + 370 - Cs[4], E0]
D["w07-p1-s2"] = Matrix([[diff(E, mm, 2)/2, diff(E, mm, bb)/2, -diff(E, mm).subs({mm: 0, bb: 0})/2], [diff(E, bb, mm)/2, diff(E, bb, 2)/2, -diff(E, bb).subs({mm: 0, bb: 0})/2]])
D["w07-p1-s3"] = [so[mm], so[bb]]
D["w07-p1-s4a"] = [diff(E, mm, 2)*diff(E, bb, 2) - diff(E, mm, bb)**2]; D["w07-p1-s4b"] = 0
D["w07-p1-s5a"] = [so[mm]*23 + so[bb], Q(41931, 100) - so[mm]*23 - so[bb]]; D["w07-p1-s5b"] = 1
assert [sign_ > 0 for sign_ in [so[mm]*ti + so[bb] - ci for ti, ci in zip(ts, Cs)]] == [False, True, True, True, False] and E.subs(so) < E0
D["w07-p2-s1"] = [1, 0, fS.subs({x: 1, y: 0})]
D["w07-p2-s2"] = [diff(fS, x, 2).subs({x: 0, y: 0}), diff(fS, y, 2)]
D["w07-p2-s3a"] = [known["w07-p2-a"], known["w07-p2-b"]]; D["w07-p2-s3b"] = 1
D["w07-p2-s4"] = [xi, known["w07-p2-c"]]
g7 = -x**2 - y**2 + 4*x*y; D["w07-p2-s5"] = [diff(g7, x, 2)*diff(g7, y, 2) - diff(g7, x, y)**2, g7.subs({x: 1, y: 1})]
D["w07-p3-s1"] = [Q(3000, 30) - 60, Pw.subs({yy: 30, ms: 2})]
D["w07-p3-s2"] = [cr[ms], known["w07-p3-a"]]; assert np_ok([41.6], [N(cr[yy])], 0.05)
D["w07-p3-s3"] = 1
e7 = Pw.subs(ms, 2); y7 = [q for q in solve(diff(e7, yy), yy) if N(q) > 0][0]
D["w07-p3-s4"] = [y7, known["w07-p3-b"]]; assert abs(N(e7.subs(yy, y7) - vals[0])) < 1e-12
D["w07-p3-s5"] = [Pw.subs({ms: Q(12, 5), yy: 25}), Pw.subs({ms: Q(12, 5), yy: 35})]; assert D["w07-p3-s5"][0] == known["w07-p3-c"]
# -- end steps

# ---------------------------------------------------------------- Week 8
Lb, Wb, Hb, lm = symbols("Lb Wb Hb lm", positive=True)
so = solve([Wb * Hb - lm, Lb * Hb - 2 * lm, Lb * Wb - 2 * lm, Lb + 2 * Wb + 2 * Hb - 108], [Lb, Wb, Hb, lm], dict=True)[0]
known["w08-p1-a"] = (Lb * Wb * Hb).subs(so); known["w08-p1-b"] = so[lm]
cc = symbols("cc", positive=True); Mc = (cc / 3) * (cc / 6)**2
assert diff(Mc, cc).subs(cc, 108) == so[lm]  # lambda = dM/dc
dt_, Lt, lt = symbols("dt Lt lt", positive=True)
so = solve([pi / 2 * dt_ * Lt - lt * pi, pi / 4 * dt_**2 - lt, Lt + pi * dt_ - 108], [dt_, Lt, lt], dict=True)[0]
known["w08-p1-c"] = (pi / 4 * dt_**2 * Lt).subs(so)
a_e, b_e = Q(6378137, 1000), Q(6356752, 1000)
xs, zs, lg = symbols("xs zs lg", real=True)
cph, sph = symbols("cph sph", positive=True)
_lag = solve([cph - lg * 2 * xs / a_e**2, sph - lg * 2 * zs / b_e**2, xs**2 / a_e**2 + zs**2 / b_e**2 - 1], [xs, zs, lg], dict=True)
_best = [q for q in _lag if (q[lg].subs({cph: 1, sph: 0}) > 0)][0]  # the maximum of f (outward normal)
def summit(phi_deg, elev):
    ph = phi_deg * deg
    sub = {cph: cos(ph), sph: sin(ph)}
    X, Z = _best[xs].subs(sub) + elev * cos(ph), _best[zs].subs(sub) + elev * sin(ph)
    return sqrt(X**2 + Z**2)
known["w08-p2-a"] = summit(Q(1464, 1000), 0)
known["w08-p2-b"] = summit(Q(1464, 1000), Q(6268, 1000))
known["w08-p2-c"] = 1000 * (known["w08-p2-b"] - summit(27 + Q(59, 60), Q(8849, 1000)))
assert N(known["w08-p2-c"]) > 2072  # NOAA: "over 2,072 meters"
rc, hc_, lc = symbols("rc hc lc", positive=True)
so = solve([4 * pi * rc + 2 * pi * hc_ - lc * 2 * pi * rc * hc_, 2 * pi * rc - lc * pi * rc**2, pi * rc**2 * hc_ - 330], [rc, hc_, lc], dict=True)[0]
known["w08-p3-a"] = 2 * so[rc]; known["w08-p3-b"] = (2 * pi * rc**2 + 2 * pi * rc * hc_).subs(so)
kk = symbols("kk", positive=True)
so_k = solve([4 * kk * pi * rc + 2 * pi * hc_ - lc * 2 * pi * rc * hc_, 2 * pi * rc - lc * pi * rc**2], [hc_, lc], dict=True)[0]
known["w08-p3-c"] = solve(so_k[hc_] / (2 * rc) - Q(1152, 660), kk)[0]
# -- steps, week 8
D["w08-p1-s1"] = [60*12*12, Q(216, 10)**3]; assert 60 + 48 == 108 and 5*Q(216, 10) == 108
box = solve([Wb*Hb - lm, Lb*Hb - 2*lm, Lb*Wb - 2*lm, Lb + 2*Wb + 2*Hb - 108], [Lb, Wb, Hb, lm], dict=True)[0]
D["w08-p1-s2a"] = [box[Hb]/box[Wb], box[Lb]/box[Wb]]; D["w08-p1-s2b"] = 1
D["w08-p1-s3"] = [box[Lb], box[Wb], known["w08-p1-a"]]; assert np_ok([1.16], [D["w08-p1-s3"][2]/(Q(216, 10)**3)], 0.005)
c8 = symbols("c", positive=True); D["w08-p1-s4"] = [Mc.subs(cc, c8), known["w08-p1-b"]]
tube = solve([pi/2*dt_*Lt - lt*pi, pi/4*dt_**2 - lt, Lt + pi*dt_ - 108], [dt_, Lt, lt], dict=True)[0]
D["w08-p1-s5a"] = [tube[Lt], known["w08-p1-c"]]; D["w08-p1-s5b"] = 1; assert simplify(pi*tube[dt_] - 2*tube[Lt]) == 0
D["w08-p2-s1"] = [Q("8.849") - Q("6.268"), a_e - b_e]
D["w08-p2-s2"] = 1
at8 = lambda ph: [N(_best[v_].subs({cph: cos(ph*deg), sph: sin(ph*deg)}), 20) for v_ in (xs, zs)]
D["w08-p2-s3"] = at8(Q("1.464")); assert np_ok([5636.60, 2974.84], at8(Q("27.983")), 0.006)
top8 = [N(summit(Q("1.464"), Q("6.268")), 20), N(summit(Q("27.983"), Q("8.849")), 20)]
D["w08-p2-s4"] = [*top8, top8[0] - top8[1]]; assert top8[0] - top8[1] > 2.072
sea8 = [N(summit(Q("1.464"), 0)), N(summit(Q("27.983"), 0))]; assert np_ok([6378.12, 6373.46], sea8, 0.006)
D["w08-p2-s5a"] = [Q("6378.12") - Q("6373.46")]; D["w08-p2-s5b"] = 1
r8 = symbols("r", positive=True); h8 = 330/(pi*r8**2); A8 = 2*pi*r8**2 + 2*pi*r8*h8
D["w08-p3-s1"] = [h8, A8.subs(r8, Q(33, 10))]
can = solve([4*pi*rc + 2*pi*hc_ - lc*2*pi*rc*hc_, 2*pi*rc - lc*pi*rc**2, pi*rc**2*hc_ - 330], [rc, hc_, lc], dict=True)[0]
D["w08-p3-s2"] = [simplify(can[hc_]/can[rc])]
D["w08-p3-s3"] = [known["w08-p3-a"], known["w08-p3-b"]]; assert np_ok([268.4, 264.4], [N(A8.subs(r8, Q(33, 10))), N(known["w08-p3-b"])], 0.05)
D["w08-p3-s4a"] = [100*(Q(2684, 2644) - 1)]; D["w08-p3-s4b"] = 1
D["w08-p3-s5a"] = [known["w08-p3-c"]]; D["w08-p3-s5b"] = 1
# -- end steps

# ---------------------------------------------------------------- Week 9
rho = 3800 + 120 * x + 96 * y * (5 - y)
known["w09-p1-a"] = integrate(rho, (y, 0, 5), (x, 0, 10))
assert integrate(rho, (x, 0, 10), (y, 0, 5)) == known["w09-p1-a"] == 240000  # Fubini; census total
known["w09-p1-b"] = integrate(rho, (y, 0, 5), (x, 5, 10)) / 25
known["w09-p1-c"] = 25 * (rho.subs({x: Q(5, 2), y: Q(5, 2)}) + rho.subs({x: Q(15, 2), y: Q(5, 2)}))
Ad = integrate(integrate(1, (x, -Q(3, 4) * y, Q(3, 4) * y)), (y, 0, 160))
assert Ad == 2 * integrate(160 - Q(4, 3) * x, (x, 0, 120))
known["w09-p2-a"] = Ad
near = integrate(integrate(1, (x, -Q(3, 4) * y, Q(3, 4) * y)), (y, 140, 160))
assert near == 2 * (integrate(20, (x, 0, 105)) + integrate(160 - Q(4, 3) * x, (x, 105, 120)))
known["w09-p2-b"] = near
known["w09-p2-c"] = integrate(integrate(160 - y, (x, -Q(3, 4) * y, Q(3, 4) * y)), (y, 0, 160)) / Ad
Rl = sqrt(54 / pi); Dl = Q(592, 1000)
known["w09-p3-a"] = integrate(integrate(Dl * (1 - r**2 / Rl**2) * r, (r, 0, Rl)), (th, 0, 2 * pi))
known["w09-p3-b"] = 1000 * known["w09-p3-a"] / 54
known["w09-p3-c"] = integrate(integrate(Dl * (1 - r**3 / Rl**3) * r, (r, 0, Rl)), (th, 0, 2 * pi))
assert abs(N(known["w09-p3-c"]) - 18.6) / 18.6 < 0.05 and abs(N(known["w09-p3-a"]) - 18.6) / 18.6 > 0.1
# -- steps, week 9
r9 = lambda a_, b_: rho.subs({x: a_, y: b_})
D["w09-p1-s1"] = [r9(Q(5, 2), Q(5, 2)), r9(Q(15, 2), Q(5, 2)), known["w09-p1-c"]]
D["w09-p1-s2"] = [integrate(rho, (y, 0, 5))]
D["w09-p1-s3"] = [known["w09-p1-a"], known["w09-p1-a"]/50]
hump = 96*y*(5 - y); assert hump.subs(y, Q(5, 2)) == 600 and integrate(hump, (y, 0, 5))/5 == 400 and known["w09-p1-c"] - known["w09-p1-a"] == 200*50
D["w09-p1-s4"] = 2
D["w09-p1-s5"] = [known["w09-p1-b"]]
D["w09-p2-s1"] = [Ad]
D["w09-p2-s2a"] = [near, 100*near/Ad]; D["w09-p2-s2b"] = 1
D["w09-p2-s3"] = [solve(Q(4, 3)*x - 140, x)[0], 160 - Q(4, 3)*110]; assert integrate(160 - Q(4, 3)*x, (x, 105, 120)) == 150
D["w09-p2-s4a"] = [known["w09-p2-c"]]; D["w09-p2-s4b"] = 2; assert known["w09-p2-c"]*Ad == 1024000
D["w09-p3-s1a"] = [Rl, 2]; D["w09-p3-s1b"] = 1
D["w09-p3-s2"] = [known["w09-p3-a"], known["w09-p3-b"]]
D["w09-p3-s3"] = [simplify(integrate((1 - r**3/Rl**3)*r, (r, 0, Rl))/Rl**2), known["w09-p3-c"]]
D["w09-p3-s4a"] = [100*(known["w09-p3-a"]/Q(186, 10) - 1), 100*(known["w09-p3-c"]/Q(186, 10) - 1)]; D["w09-p3-s4b"] = 1
# -- end steps

# ---------------------------------------------------------------- Week 10
Rs = 300; fz = Rs - sqrt(Rs**2 - x**2 - y**2)
integrand = sqrt(1 + diff(fz, x)**2 + diff(fz, y)**2)
pol = simplify(integrand.subs({x: r * cos(th), y: r * sin(th)}))
for rv, tv in ((50, 0.3), (120, 1.7), (249, 4.0)):
    assert abs(N(pol.subs({r: rv, th: tv})) - N(Rs / sqrt(Rs**2 - rv**2))) < 1e-12
cap = lambda c_: integrate(integrate(Rs / sqrt(Rs**2 - r**2) * r, (r, 0, c_)), (th, 0, 2 * pi))
known["w10-p1-a"] = cap(250); known["w10-p1-b"] = cap(150); known["w10-p1-c"] = cap(250) / 4500
assert abs(N(pi * 150**2) - 7e4) / 7e4 < 0.02  # paper: illuminated area ~7e4 m^2
d0a, Ha, Ra = Q(1217, 1000), 8500, 6371000
rr, ph = symbols("rr ph", positive=True)
known["w10-p2-a"] = integrate(d0a * exp(-s / Ha), (s, 0, oo))
assert abs(N(known["w10-p2-a"] * Q(982, 100) / 100) - 1014) < 5  # column weight vs published surface pressure (hPa)
Mtot = integrate(integrate(integrate(d0a * exp(-(rr - Ra) / Ha) * rr**2 * sin(ph), (rr, Ra, oo)), (ph, 0, pi)), (th, 0, 2 * pi))
known["w10-p2-b"] = Mtot / 10**18
M11 = integrate(integrate(integrate(d0a * exp(-(rr - Ra) / Ha) * rr**2 * sin(ph), (rr, Ra, Ra + 11000)), (ph, 0, pi)), (th, 0, 2 * pi))
known["w10-p2-c"] = M11 / Mtot
ae, be, ai, bi = Q(189, 2), 78, Q(87, 2), Q(55, 2)
def ell(a, b, f):
    J = Matrix([[a * cos(th), -a * r * sin(th)], [b * sin(th), b * r * cos(th)]]).det()
    return integrate(integrate(f(a * r * cos(th), b * r * sin(th)) * simplify(J), (r, 0, 1)), (th, 0, 2 * pi))
Aout = ell(ae, be, lambda X, Y: 1); Ain = ell(ai, bi, lambda X, Y: 1)
known["w10-p3-a"] = Aout; known["w10-p3-b"] = Aout - Ain
known["w10-p3-c"] = sqrt((ell(ae, be, lambda X, Y: X**2 + Y**2) - ell(ai, bi, lambda X, Y: X**2 + Y**2)) / (Aout - Ain))
# -- steps, week 10
D["w10-p1-s1"] = [pol.subs({r: 0, th: 1}), N(pol.subs({r: 250, th: 1}))]
c10 = symbols("c", positive=True); cap10 = 2*pi*Rs*(Rs - sqrt(Rs**2 - c10**2)); assert all(abs(N(cap10.subs(c10, v_) - cap(v_))) < 1e-8 for v_ in (120, 150, 250))
D["w10-p1-s2"] = [cap10]
extra = lambda v_: 100*(cap(v_)/(pi*v_**2) - 1)
D["w10-p1-s3"] = [cap(250), extra(250)]; D["w10-p1-s4a"] = [cap(150), extra(150)]; D["w10-p1-s4b"] = 1
D["w10-p1-s5"] = [known["w10-p1-c"]]
col = known["w10-p2-a"]; D["w10-p2-s1"] = [col, col*Q(982, 100)/100]
D["w10-p2-s2a"] = 1; D["w10-p2-s2b"] = [integrate(sin(ph), (ph, 0, pi), (th, 0, 2*pi))]
D["w10-p2-s3"] = [known["w10-p2-b"], 4*pi*Ra**2*col/10**18]
D["w10-p2-s4"] = [1 - exp(-Q(110, 85)), Q(85, 10)*log(2)]; assert abs(N(D["w10-p2-s4"][0] - known["w10-p2-c"])) < 0.002
D["w10-p2-s5a"] = [100*(known["w10-p2-b"]/Q(51, 10) - 1)]; D["w10-p2-s5b"] = 2
Jr = simplify(Matrix([[ae*cos(th), -ae*r*sin(th)], [be*sin(th), be*r*cos(th)]]).det())
D["w10-p3-s1"] = [Jr]
D["w10-p3-s2"] = [Aout, 100*(1 - Aout/24000)]
D["w10-p3-s3"] = [Aout - Ain, (Aout - Ain)/50000]
D["w10-p3-s4"] = 1; assert np_ok([1.21, 1.58], [ae/be, ai/bi], 0.005)
D["w10-p3-s5"] = [known["w10-p3-c"]]
# -- end steps

# ---------------------------------------------------------------- compare with the workbook
def as_number(expr, point={}):
    e = str(expr).replace("^", "**")
    return N(sympify(e, locals={"log": log, "ln": log, "pi": pi, "e": exp(1), "sqrt": sqrt, "exp": exp,
                                "asin": asin, "acos": acos, "atan": atan} | {k: sympify(v) for k, v in point.items()}), 15)

# ---- Numbers quoted in solutions and discussions (exposition passes) ----
def prose_checks():
    """Re-derive numbers stated in prose; each assert names the problem it belongs to."""
    import math
    from sympy import Rational, integrate, nsolve
    x = symbols("x", real=True)
    # W05-P2: 9.716 is about 1.1% below 9.820; worst case 1.35%
    g = 4 * math.pi**2 * 67 / 16.5**2
    assert abs((1 - g / 9.820) * 100 - 1.06) < 0.01 and abs(100 * (0.5 / 67 + 0.1 / 16.5) - 1.352) < 0.001
    # W05-P2 discussion: 0.98% and 1.05%
    assert abs(100 * (0.25 / 67 + 0.1 / 16.5) - 0.979) < 0.001 and abs(100 * (0.5 / 67 + 0.05 / 16.5) - 1.049) < 0.001
    # W06-P1: track incline arcsin(1026/2300) ~ 26.5 deg
    assert abs(math.degrees(math.asin(1026 / 2300)) - 26.49) < 0.01
    # W06-P2: Coriolis 2*Omega*sin(16.73 deg)*v ~ 0.004 m/s^2, ~2% of 0.179
    v = math.sqrt(50000 * 0.1791)
    cor = 2 * 7.292e-5 * math.sin(math.radians(16.73)) * v
    assert abs(v - 94.6) < 0.1 and abs(cor - 0.0040) < 0.0002 and 0.02 < cor / 0.1791 < 0.025
    # W09-P2 discussion: parabolic bulge of 20 km
    B = 20 * (1 - x**2 / 120**2)
    total = Rational(3, 4) * 160**2 + integrate(B, (x, -120, 120))
    xs = nsolve(Rational(4, 3) * x - (140 + B), x, 107)
    band = 2 * (20 * xs + integrate(160 + B - Rational(4, 3) * x, (x, xs, 120)))
    assert total == 22400 and abs(band - 4558.4) < 0.1 and abs(band / total - 0.2035) < 0.0005
    # W10-P2 discussion: half-mass height with curvature ~ 5.91 km (16 m above H ln 2)
    R_, H_ = 6.371e6, 8500.0
    F = lambda t: -H_ * math.exp(-t / H_) * ((R_ + t)**2 + 2 * H_ * (R_ + t) + 2 * H_**2)
    lo, hi = 5000.0, 7000.0
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if (F(mid) - F(0)) < -F(0) / 2 else (lo, mid)
    assert abs(lo - 5907.5) < 0.5 and abs(lo - H_ * math.log(2) - 15.7) < 0.5
    print("PASS: numbers added to solutions and discussions re-derived.")

def same(got, want, point={}):
    return abs(N(got, 15) - as_number(want, point)) <= 1e-9 * max(1, abs(N(got, 15)))

def matches(q, dv):
    """Does an independently derived value agree with the stored answer, as the site would read it?"""
    if q["kind"] == "choice":
        return str(dv) == str(q["expected"])
    if q["kind"] == "vector":
        return all(same(a_, b_) for a_, b_ in zip(dv, q["expected"], strict=True))
    if q["kind"] == "matrix":
        want = q["expected"]
        return dv.shape == (len(want), len(want[0])) and all(same(dv[i, j], want[i][j]) for i in range(dv.rows) for j in range(dv.cols))
    if q["kind"] == "fields":
        for a_, f_ in zip(dv, q["fields"], strict=True):
            for point in f_.get("at", [{}]):  # a formula is compared at each of its sample points
                if not same(sympify(a_).subs({v: point[v.name] for v in sympify(a_).free_symbols}), f_["expected"], point):
                    return False
        return True
    return same(dv, q["expected"])

def main():
    seen = set()
    for n in range(2, 11):
        wk = import_module(f"week_{n:02d}").WEEK
        for pi_, p in enumerate(wk["problems"], 1):
            for q in numbered(p, f"w{n:02d}-p{pi_}")["questions"]:
                assert q["id"] in D, ("no derivation", q["id"])
                assert matches(q, D[q["id"]]), (q["id"], D[q["id"]], q["expected"])
                seen.add(q["id"])
    assert seen == set(D), ("derivations without a question", set(D) - seen)
    checked = len(seen)
    print(f"PASS: {checked} checked answers re-derived independently in SymPy and matched to the workbook.")
    prose_checks()

if __name__ == "__main__":
    main()
