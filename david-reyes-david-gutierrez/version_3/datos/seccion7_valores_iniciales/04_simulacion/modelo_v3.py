"""Comprobación de consistencia de los valores iniciales del modelo V3.

Euler, dt = 0.25 semanas, horizonte 104 semanas. Reproduce las ecuaciones
de la sección 4 del documento con los valores de la sección 7.
"""
import math
import sys

import numpy as np

DT = 0.25
T_END = 104.0

BASE = dict(
    N=6, p0=2.0, f=0.10, B0=216.0, D0=22.0,
    K0=0.47, a_max=0.9, U0=0.90,
    M_inf=0.9, M0=0.44, M48=0.61, M_speed=1.0,
    g=1.40, delta_h=0.21, delta_ia=0.64,
    r0=0.60, kappa=0.30,
    lam=0.05, mu=0.017,
    tauK=8.0, tauV=4.0,
    alpha=0.5, beta=0.70, gamma=1.0, eta=0.0085,
    r_min=0.0, ai=True, fixK=False,
)

ED_X = [0.0, 0.10, 0.20, 0.50, 1.00]
ED_Y = [1.00, 0.77, 0.67, 0.58, 0.50]
EP_X = [0.0, 1.0, 1.5, 2.0]
EP_Y = [1.0, 1.0, 0.7, 0.4]
STARTS = [26.0, 52.0, 78.0]


def ED(x):
    return float(np.interp(x, ED_X, ED_Y))


def EP(p):
    return float(np.interp(p, EP_X, EP_Y))


def M_of(t, p):
    # logística que pasa por M(0)=M0 y M(48)=M48 con asíntota M_inf
    c0 = math.log(p["M_inf"] / p["M0"] - 1.0)
    c48 = math.log(p["M_inf"] / p["M48"] - 1.0)
    k = (c0 - c48) / 48.0 * p["M_speed"]
    return p["M_inf"] / (1.0 + math.exp(c0 - k * t))


def run(**over):
    p = dict(BASE, **over)
    N, p0, f, B0 = p["N"], p["p0"], p["f"], p["B0"]
    V0 = N * p0 * (1 - f) * ED(p["D0"] / B0)
    B, C, D, K, U = B0, 0.0, p["D0"], p["K0"], p["U0"]
    V = None
    rows = []
    finish = {}
    proj = 0
    t = 0.0
    n = int(round(T_END / DT))
    for i in range(n + 1):
        t = i * DT
        M = M_of(t, p)
        a = p["a_max"] * K if p["ai"] else 0.0
        x = D / B0
        e_d = ED(x)
        cap = N * p0 * (1 - f) * e_d
        nxt = next((s for s in STARTS if s > t + 1e-9), T_END)
        Tr = max(nxt - t, 1.0)
        mult = 1 + p["g"] * a * M
        Des_pot = cap * mult
        P = B / (Tr * Des_pot) if Des_pot > 0 else 0.0
        r = p["r0"] * U * (1 - p["kappa"] * K) * EP(P)
        r = max(r, p["r_min"])
        Des = min(Des_pot, B / DT)
        Gen = Des * (p["delta_h"] * (1 - a) + p["delta_ia"] * (1 - M) * a) * (1 - r)
        Pago = min(D / DT, N * p0 * f * e_d)
        if V is None:
            V = Des
        I = p["eta"] * D * (1 - r)
        Kstar = min(1.0, max(0.0, p["K0"] + p["alpha"] * (V / V0 - 1) + p["beta"] * M - p["gamma"] * I))
        rows.append(dict(t=t, B=B, C=C, D=D, K=K, U=U, M=M, a=a, r=r, Des=Des,
                         Gen=Gen, Pago=Pago, P=P, I=I, Kstar=Kstar, ED=e_d, mult=mult))
        if i == n:
            break
        # proyecto terminado
        if B <= 1e-6 and proj not in finish:
            finish[proj] = t
        # integración
        dB = -Des
        B = B + DT * dB
        C = C + DT * Des
        D = D + DT * (Gen - Pago)
        if not p["fixK"]:
            K = K + DT * (Kstar - K) / p["tauK"]
        U = U + DT * (p["lam"] * (1 - a) * (1 - U) - p["mu"] * a * (1 - r) * U)
        V = V + DT * (Des - V) / p["tauV"]
        # pulso de proyecto nuevo
        tn = t + DT
        for s in STARTS:
            if abs(tn - s) < 1e-9:
                if proj not in finish:
                    finish[proj] = None  # no terminó a tiempo
                proj += 1
                B += B0
    return rows, finish


def at(rows, t):
    return min(rows, key=lambda r: abs(r["t"] - t))


SCEN = {
    "E0": dict(ai=False, fixK=True),
    "E1": dict(),
    "E2": dict(r_min=0.70),
    "E3": dict(f=0.20),
    "E4": dict(M_speed=2.0),
    "E5": dict(M_speed=2.0, kappa=0.60),
    "E6": dict(r_min=0.70, f=0.20, M_speed=2.0),
}

if __name__ == "__main__":
    which = sys.argv[1:] or list(SCEN)
    for name in which:
        rows, fin = run(**SCEN[name])
        r0 = rows[0]
        print(f"== {name}")
        print("  t0: Des=%.2f Gen=%.3f Pago=%.3f r=%.3f a=%.3f P=%.2f mult=%.3f I=%.3f K*=%.3f" % (
            r0["Des"], r0["Gen"], r0["Pago"], r0["r"], r0["a"], r0["P"], r0["mult"], r0["I"], r0["Kstar"]))
        for tt in (13, 26, 48, 52, 78, 104):
            q = at(rows, tt)
            print("  t=%5.1f C=%6.1f D=%6.1f K=%.2f a=%.2f U=%.2f r=%.2f M=%.2f B=%6.1f Des=%.2f ED=%.2f" % (
                q["t"], q["C"], q["D"], q["K"], q["a"], q["U"], q["r"], q["M"], q["B"], q["Des"], q["ED"]))
        print("  fin proyectos:", fin)
