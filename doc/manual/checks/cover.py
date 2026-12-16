"""The cover's figure (figures/cover.tex): the shock Hugoniots of the class
explosive, Material X, in the Us-up plane, at reaction progress lambda =
0, 0.25, 0.5, 0.75 and 1, all from the unreacted state at rest, with the
line Us = D_CJ, the CJ state and the von Neumann spike. Run:
python3 doc/manual/checks/cover.py          ('ok' per check)
python3 doc/manual/checks/cover.py --write  (also rewrites the curves'
                                             coordinates in cover.tex)

Material X is the class deck's (input/me697_hvrb_2p00.deck); the closure
is chapter 7's (one density, one temperature, eqs. theta and pmix), with
the solid's zero-temperature curve from its isentrope from rest. Along a
Hugoniot from rest e = P (V0 - V)/2, and the closure's P is linear in e at
fixed (rho, lambda), P = A + B e, so P = A/(1 - B (V0 - V)/2) exactly; then
up = sqrt(P (V0 - V)) and Us = up/eta. Units: g/cm^3, km/s, GPa, kJ/g."""
import os
import re
import sys
import mpmath as mp

def ok(name, cond=True):
    assert cond, name
    print('ok ', name)

mp.mp.dps = 20
R0, C0, S1, S2, G0 = (mp.mpf(x) for x in ('1.60', '2.50', '1.80', '-0.10', '1.20'))
CV = mp.mpf('1.1633418e-3')                 # kJ/(g K)
T0, GAM, Q = mp.mpf(298), mp.mpf('2.60'), mp.mpf('4.8828')
V0 = 1/R0

def hug(rh):                                # the unreacted Hugoniot
    et = 1 - R0/rh
    a = 1 - S1*et
    us = 2*C0/(a + mp.sqrt(a*a - 4*S2*et*et))
    return et, us, R0*et*us**2

def Pi(rh):                                 # Mie-Gruneisen, compression
    et, us, ph = hug(rh)
    return ph*(1 - G0*et/2)

_ec = {}
def ec(rh):                                 # zero-temperature energy
    k = str(rh)
    if k not in _ec:
        g = R0*G0                           # e_S: integrating factor exp(g/rho)
        eS = mp.exp(-g/rh)*mp.quad(lambda r: mp.exp(g/r)*Pi(r)/r**2, [R0, rh])
        _ec[k] = eS - CV*T0*mp.exp(G0*(1 - R0/rh))
    return _ec[k]

def state(rh, lam):                         # (up, Us, P) on the lambda Hugoniot
    dv = V0 - 1/rh
    e_c = ec(rh)
    Pc = Pi(rh) + R0*G0*e_c
    B = (1 - lam)*R0*G0 + lam*(GAM - 1)*rh
    A = (1 - lam)*Pc + B*(lam*Q - (1 - lam)*e_c)
    den = 1 - B*dv/2
    if den <= 0:
        return None
    P = A/den
    up = mp.sqrt(P*dv)
    return up, up/(1 - R0/rh), P

#*** The numbers the cover rests on.
D = mp.sqrt(2*(GAM**2 - 1)*Q)
ok('D_CJ = sqrt(2 (gamma^2 - 1) Q) = %.5f km/s (Chapter 8: 7.500; Q = 4.8828 kJ/g, rounded)' % D,
   abs(D - mp.mpf('7.5')) < mp.mpf('5e-5'))
upcj = D/(GAM + 1)
f = lambda rh: state(rh, 1)[1]
rcj = mp.findroot(lambda rh: mp.diff(f, rh), R0*mp.mpf('1.6'))
ok('the lambda = 1 curve is least, Us = %.6f km/s, at up = %.6f km/s = '
   'D/(gamma + 1): the CJ state (P = %.3f GPa)'
   % (f(rcj), state(rcj, 1)[0], state(rcj, 1)[2]),
   abs(f(rcj) - D) < mp.mpf('1e-10') and abs(state(rcj, 1)[0] - upcj) < mp.mpf('1e-6'))
worst = max(abs(state(R0*mp.mpf(x), 0)[1] - (C0 + S1*state(R0*mp.mpf(x), 0)[0]
            + S2/C0*state(R0*mp.mpf(x), 0)[0]**2)) for x in ('1.1', '1.4', '1.7', '2.0'))
ok('the lambda = 0 curve is the solid\'s Us = C0 + S1 up + (S2/C0) up^2 '
   '(to %.0e km/s)' % worst, worst < mp.mpf('1e-15'))
upvn = (-S1 + mp.sqrt(S1**2 - 4*S2/C0*(C0 - D)))/(2*S2/C0)
ok('von Neumann spike, lambda = 0 at Us = D_CJ: up = %.4f km/s, P = %.2f GPa'
   % (upvn, R0*D*upvn), abs(upvn - mp.mpf('2.9744')) < mp.mpf('5e-5'))

#*** The curves, sampled in density; kept where Us <= 11.6 and up <= 3.75.
LAMS = ('0', '0.25', '0.5', '0.75', '1')
fs = [1 + mp.mpf('0.0025')*i for i in range(1, 40)] + \
     [mp.mpf('1.1') + mp.mpf('0.01')*i for i in range(0, 91)]
curves = {}
for l in LAMS:
    pts = []
    for fr in fs:
        s = state(R0*fr, mp.mpf(l))
        if s is None:
            break
        if s[1] <= mp.mpf('11.6') and s[0] <= mp.mpf('3.75'):
            pts.append((s[0], s[1]))
    curves[l] = pts
mins = {l: min(p[1] for p in curves[l]) for l in LAMS[1:4]}
ok('each partly burnt curve dips below D_CJ (least Us: %s km/s), so the '
   'line Us = D_CJ crosses it' % ', '.join('%.2f' % mins[l] for l in LAMS[1:4]),
   all(m < D for m in mins.values()))
# Near the spike the partly burnt curves pass a little below the unreacted
# one: at the spike's density, burning lowers the pressure (Chapter 7, why
# burning can raise it, and when not). Recorded, not hidden: the gap is
# under 3% in Us, a few points at the cover's scale.
gap = 0
for l in LAMS[1:4]:
    for up, us in curves[l]:
        if up > 2:
            gap = max(gap, (C0 + S1*up + S2/C0*up**2 - us)/us)
ok('above up = 2 km/s the partly burnt curves run at most %.1f%% below the '
   'unreacted curve (they cross it near the spike)'
   % (100*gap), 0 < gap < 0.03)

#*** The coordinates in cover.tex: they are these curves.
here = os.path.dirname(os.path.abspath(__file__))
tex = os.path.join(here, '..', 'figures', 'cover.tex')
def block(l):
    s = ' '.join('(%.3f,%.3f)' % (float(u), float(v)) for u, v in curves[l])
    return re.sub(r'(.{1,70})( |$)', r'\1\n    ', s).rstrip()
src = open(tex).read()
new = src
for l in LAMS:
    pat = r'(%% curve lambda=%s\n    \\def\\curve[A-E]\{)(.*?)(\})' % re.escape(l)
    new = re.sub(pat, lambda m: m.group(1) + block(l) + m.group(3), new, flags=re.S)
if '--write' in sys.argv:
    open(tex, 'w').write(new)
    print('     wrote the curves into figures/cover.tex')
ok('figures/cover.tex carries these curves (5 of them, %d points)'
   % sum(len(c) for c in curves.values()), new == open(tex).read())
