"""Chapter 6's derivations, and the numbers it quotes. Run:
python3 doc/manual/checks/ch6_materials.py  ('ok' per check).

Part 1 is symbolic (sympy): the Mie-Gruneisen pressure and its volume-only
part, the sound speed, the expansion cubic, and the temperature's
thermodynamic consistency. Part 2 is numeric (mpmath, 30 digits), on the
class deck's four materials (input/me697_double_shock_2p00.deck): the
cubic against the Hugoniot form continued into expansion, the sound speed
at zero pressure in tension, the limiting compressions, the wrong slope's
sound speed, and the estimates of G0."""
import sympy as sp
import mpmath as mp

def ok(name, cond=True):
    assert cond, name
    print('ok ', name)

#*** Part 1a. The volume-only part. With e_H = P_H (V0 - V)/2 and
#     V0 - V = eta/R0: Pi = P_H - R0 G0 e_H = P_H (1 - G0 eta/2).
R0, C0, S1, S2, G0, eta, PH = sp.symbols('R0 C0 S1 S2 G0 eta P_H', positive=True)
eH = PH*(eta/R0)/2
ok('Pi = P_H - R0 G0 e_H = P_H (1 - G0 eta/2)',
   sp.simplify(PH - R0*G0*eH - PH*(1 - G0*eta/2)) == 0)

#*** Part 1b. The sound speed. P(V, e) = R0 G0 e + Pi(V); along an
#     isentrope de = -P dV, so (dP/dV)_s = Pi'(V) - R0 G0 P and
#     c^2 = -V^2 (dP/dV)_s = V^2 (R0 G0 P - Pi'(V)).
V, e = sp.symbols('V e', positive=True)
Pif = sp.Function('Pi')(V)
P = R0*G0*e + Pif
dPdV_s = sp.diff(P, V) + sp.diff(P, e)*(-P)
ok('c^2 = -V^2 (dP/dV)_s = V^2 (R0 G0 P - Pi\'(V))',
   sp.simplify(-V**2*dPdV_s - V**2*(R0*G0*P - sp.diff(Pif, V))) == 0)
# at zero pressure, c^2 = dPi/drho (V = 1/rho)
rho = sp.symbols('rho', positive=True)
Pir = sp.Function('Pi_r')(rho)
ok('at P = 0: c^2 = -V^2 dPi/dV = dPi/drho',
   sp.simplify((-V**2*sp.diff(Pir.subs(rho, 1/V), V)).subs(V, 1/rho)
               - sp.diff(Pir, rho)) == 0)

#*** Part 1c. The compression branch as a function of rho, from the
#     Hugoniot root (eq:sh-hugoniot), and its Taylor series at R0.
r = sp.symbols('r', positive=True)          # density
et = (r - R0)/r
a = 1 - S1*et
Us = 2*C0/(a + sp.sqrt(a**2 - 4*S2*et**2))
PHr = R0*et*Us**2
Pic = PHr*(1 - G0*et/2)
x = sp.symbols('x')
ser = sp.series(Pic.subs(r, R0 + x), x, 0, 4).removeO()
a1 = C0**2
a2 = C0**2/R0*(4*S1 - 2 - G0)
a3 = 6*C0**2/R0**2*(3*S1**2 - 4*S1 - G0*S1 + G0 + 2*S2 + 1)
cubic = a1*x + a2*x**2/2 + a3*x**3/6
ok('the expansion cubic is the compression form\'s Taylor series to x^3 '
   '(a1 = C0^2, a2, a3 as in module eos)',
   sp.simplify(sp.expand(ser - cubic)) == 0)
ok('so c^2 at P = 0 is C0^2 at R0',
   sp.simplify(sp.diff(cubic, x).subs(x, 0) - C0**2) == 0)
# The isentrope from rest, P_S = Pi + R0 G0 e_S, de_S/drho = P_S/rho^2,
# e_S(R0) = 0, to second order in x: e_S = a1 x^2/(2 R0^2) + ..., so its
# K_s = rho dP_S/drho has K_s' = dK_s/dP_S = 1 + R0 P_S''/P_S' = 4 S1 - 1
# at rest, the classic relation of a linear U_s-u_p fit (S2 enters at
# the next order).
PS2 = a1*x + (a2/2 + R0*G0*a1/(2*R0**2))*x**2
Kp = 1 + R0*sp.diff(PS2, x, 2).subs(x, 0)/sp.diff(PS2, x).subs(x, 0)
ok("K_s' at rest = 4 S1 - 1 (on the isentrope from rest)",
   sp.simplify(Kp - (4*S1 - 1)) == 0)

#*** Part 1d. Temperature. rho Gamma = R0 G0, so on an isentrope
#     d ln T/d ln rho = Gamma = G0 R0/rho, T_S = T0 exp(G0 eta); then
#     e(V, T) = e_S(V) + CV (T - T_S(V)) is thermodynamically consistent:
#     (de/dV)_T = T (dP/dT)_V - P (the Maxwell relation).
T, T0, CV = sp.symbols('T T0 C_V', positive=True)
etaV = 1 - R0*V
TS = T0*sp.exp(G0*etaV)
gam = G0*R0*V                                    # Gamma = R0 G0 / rho
ok('T_S = T0 exp(G0 eta) solves d ln T/d ln V = -Gamma (an isentrope)',
   sp.simplify(sp.diff(sp.log(TS), V)*V + gam) == 0)
eS = sp.Function('e_S')(V)
eVT = eS + CV*(T - TS)
PVT = R0*G0*eVT + Pif
# e_S is an isentrope: de_S/dV = -P(V, e_S) = -(R0 G0 e_S + Pi)
maxwell = sp.diff(eVT, V) - (T*sp.diff(PVT, T) - PVT)
maxwell = maxwell.subs(sp.Derivative(eS, V), -(R0*G0*eS + Pif))
ok('(de/dV)_T = T (dP/dT)_V - P, identically; (dP/dT)_V = R0 G0 C_V',
   sp.simplify(maxwell) == 0 and sp.simplify(sp.diff(PVT, T) - R0*G0*CV) == 0)
ok('the gold standard\'s C_V: 1.35e11 erg/(g eV) / 11604.5 K/eV '
   '= 1.16334 J/(g K)', abs(1.35e11*1e-7/11604.5 - 1.1633418) < 1e-6)

#*** Part 2. The class deck's four materials.
mp.mp.dps = 30
mats = {'Ta': (16.65, 3.40, 1.20, 0.0, 1.60), 'Al': (2.78, 5.30, 1.34, 0.0, 2.00),
        'MatX': (1.60, 2.50, 1.80, -0.10, 1.20),
        'PMMA': (1.187, 2.55, 1.54, 0.0, 0.90)}
mats = {k: tuple(mp.mpf(str(v)) for v in t) for k, t in mats.items()}

def hug(rh, m):
    R0, C0, S1, S2, G0 = m
    et = (rh - R0)/rh
    a = 1 - S1*et
    us = 2*C0/(a + mp.sqrt(a*a - 4*S2*et*et))
    ph = R0*et*us**2
    return et, us, ph

def Pi(rh, m, cubic_tension=True):
    R0, C0, S1, S2, G0 = m
    if rh < R0 and cubic_tension:
        x = rh - R0
        a1 = C0**2
        a2 = C0**2/R0*(4*S1 - 2 - G0)
        a3 = 6*C0**2/R0**2*(3*S1**2 - 4*S1 - G0*S1 + G0 + 2*S2 + 1)
        return x*(a1 + x*(a2/2 + x*a3/6))
    et, us, ph = hug(rh, m)
    return ph*(1 - G0*et/2)

def c2(rh, p, m):                               # V^2 (R0 G0 P - Pi'(V))
    R0, C0, S1, S2, G0 = m
    dpidrho = mp.diff(lambda q: Pi(q, m), rh)
    return (R0*G0*p + rh**2*dpidrho)/rh**2

worst = 0
for n, m in mats.items():
    R0 = m[0]
    rh = R0/mp.mpf('1.1')
    rel = abs(Pi(rh, m)/Pi(rh, m, False) - 1)
    worst = max(worst, rel)
ok('at V = 1.1 V0 the cubic and the Hugoniot form continued into '
   'expansion agree to %.1e (relative; 3 to 4 digits)' % worst, worst < 2e-3)

okc = all(c2(m[0]*mp.mpf(f)/1000, 0, m) > 0
          for m in mats.values() for f in range(1, 1000))
ok('c^2 > 0 at P = 0 from rho -> 0 to R0, all four class materials', okc)

lims = {n: 1/m[2] for n, m in mats.items() if m[3] == 0}
ok('limiting compression 1/S1 (S2 = 0): Ta %.3f, Al %.3f, PMMA %.3f'
   % (lims['Ta'], lims['Al'], lims['PMMA']),
   abs(lims['Ta'] - 0.833) < 1e-3 and abs(lims['Al'] - 0.746) < 1e-3
   and abs(lims['PMMA'] - 0.649) < 1e-3)

# The wrong slope: dP_H/dV (along the Hugoniot) in place of (dP/dV)_e.
def c_both(et, m):
    R0, C0, S1, S2, G0 = m
    rh = R0/(1 - et)
    _, _, ph = hug(rh, m)
    good = mp.sqrt(c2(rh, ph, m))
    dphdV = mp.diff(lambda v: hug(1/v, m)[2], 1/rh)
    bad = mp.sqrt((R0*G0*ph - dphdV)/rh**2)
    return good, bad
g, b = c_both(mp.mpf('0.1'), mats['MatX'])
err01 = b/g - 1
ok('Material X at eta = 0.1: the wrong slope gives c %.1f %% high' % (100*err01),
   0.04 < err01 < 0.06)
# Material X's first shock from Al at 1.50 km/s: impedance match
mX, mA = mats['MatX'], mats['Al']
def match(v):
    f = lambda u: (mX[0]*(mX[1] + mX[2]*u + mX[3]/mX[1]*u*u)*u
                   - mA[0]*(mA[1] + mA[2]*(v - u))*(v - u))
    return mp.findroot(f, v/2)
up = match(mp.mpf('1.5'))
us = mX[1] + mX[2]*up + mX[3]/mX[1]*up**2
etx = up/us
g, b = c_both(etx, mX)
err15 = b/g - 1
ok('Material X shocked by Al at 1.50 km/s (eta = %.3f): c %.1f %% high'
   % (etx, 100*err15), 0.09 < err15 < 0.13)

# Estimates of G0 from S1: Gamma = K'/2 - 1/2 (Dugdale-MacDonald), with
# K' = 4 S1 - 1, is 2 S1 - 1.
for n in ('Ta', 'Al', 'MatX', 'PMMA'):
    print('     %-5s S1 %.2f  2 S1 - 1 = %.2f   deck G0 %.2f'
          % (n, mats[n][2], 2*mats[n][2] - 1, mats[n][4]))
# Gruneisen's relation for aluminum, from handbook values at room
# temperature: beta (volume) 69e-6 /K, C_P 0.897 J/(g K), C0 5.30 km/s
gA = 69e-6*(5.30e3)**2/897.0
ok('aluminum by Gruneisen\'s relation, beta C0^2/C_P = %.2f' % gA,
   2.0 < gA < 2.3)
ok('Dulong-Petit for aluminum: 3R/M = %.3f J/(g K) (measured 0.897)'
   % (3*8.314462618/26.9815385), abs(3*8.314462618/26.9815385 - 0.924) < 1e-3)

# Fig. 6.1: aluminum shocked to u_p = 1.00 km/s, released along its
# isentrope (de = -P dV, RK4 in floats) to P = 0.
mA_f = tuple(float(v) for v in mats['Al'])
def P_f(Vv, ee):
    return mA_f[0]*mA_f[4]*ee + float(Pi(mp.mpf(1/Vv), mats['Al']))
R0a, C0a, S1a = mA_f[0], mA_f[1], mA_f[2]
V0a = 1/R0a
upa = 1.0
usa = C0a + S1a*upa
V1 = V0a*(1 - upa/usa)
e1 = 0.5*upa**2
P1 = R0a*usa*upa
Vv, ee, hh = V1, e1, (1.02*V0a - V1)/1500
pa = P_f(Vv, ee)
while True:
    f = lambda Vx, ex: -P_f(Vx, ex)
    k1 = f(Vv, ee); k2 = f(Vv + hh/2, ee + hh/2*k1)
    k3 = f(Vv + hh/2, ee + hh/2*k2); k4 = f(Vv + hh, ee + hh*k3)
    en = ee + hh/6*(k1 + 2*k2 + 2*k3 + k4); Vn = Vv + hh
    pn = P_f(Vn, en)
    if pn <= 0:
        Vf = Vv + hh*pa/(pa - pn)
        break
    Vv, ee, pa = Vn, en, pn
ok('aluminum at u_p = 1.00 km/s: %.2f GPa, V/V0 = %.4f; released to P = 0 '
   'at V/V0 = %.4f (in expansion)' % (P1, V1/V0a, Vf/V0a),
   abs(P1 - 18.46) < 0.01 and abs(Vf/V0a - 1.0040) < 1e-4)

# The class problem's first shock in Material X (Al flyer, five cases):
# u_p, P, eta, U_s, c behind the shock and the Hugoniot temperature, with
# the gold standard's C_V and T0 = 298 K. e_S by the ODE in rho (forward).
cvX = mp.mpf('1.1633418e-3')                     # kJ/(g K)
T0X = mp.mpf(298)
R0x, C0x, S1x, S2x, G0x = mX
fS = lambda q, es: (R0x*G0x*es + Pi(q, mX))/q**2
eSfun = mp.odefun(fS, R0x, 0)
rows = []
for v in ('1.00', '1.25', '1.50', '1.75', '2.00'):
    up = match(mp.mpf(v))
    us = C0x + S1x*up + S2x/C0x*up**2
    et = up/us
    rh = R0x/(1 - et)
    ph = R0x*us*up
    eh = up**2/2
    cc = mp.sqrt(c2(rh, ph, mX))
    TH = T0X*mp.exp(G0x*et) + (eh - eSfun(rh))/cvX
    rows.append((v, up, ph, et, us, cc, TH))
    print('     %s km/s: u_p %.4f  P %.3f GPa  eta %.4f  U_s %.4f  c %.4f  T_H %.1f K'
          % (v, up, ph, et, us, cc, TH))
ok('the class problem at 2.00 km/s: P = 10.736 GPa (the gold standard)',
   abs(rows[-1][2] - mp.mpf('10.736')) < 5e-4)
ok('behind every first shock, U_s - u_p < c (the shock is subsonic behind)',
   all(r[4] - r[1] < r[5] for r in rows))
ok('from 1.00 to 2.00 km/s the temperature rise grows %.2f times, the '
   'pressure %.2f times' % ((rows[-1][6] - T0X)/(rows[0][6] - T0X),
                            rows[-1][2]/rows[0][2]),
   (rows[-1][6] - T0X)/(rows[0][6] - T0X) > 3 and
   abs(rows[-1][2]/rows[0][2] - 2.5) < 0.05)
