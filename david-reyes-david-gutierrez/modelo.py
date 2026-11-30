# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "matplotlib"]
# ///
"""Modelo de simulación (versión 5; ecuaciones y valores de la versión 3).

Euler, dt = 0.25 semanas, horizonte 104 semanas. Reproduce las ecuaciones
de la sección 4 del documento con los valores de la sección 7.

Uso:  uv run modelo.py [E0 E1 ...] [--no-mostrar]
Imprime los escenarios pedidos (todos por defecto), guarda las gráficas en
version_5/figuras/ y las abre en pantalla (salvo con --no-mostrar).
"""
import argparse
import math
from pathlib import Path

import numpy as np

DT = 0.25
T_END = 104.0

ED_X = [0.0, 0.10, 0.20, 0.50, 1.00]
ED_Y = [1.00, 0.77, 0.67, 0.58, 0.50]
EP_X = [0.0, 1.0, 1.5, 2.0]
EP_Y = [1.0, 1.0, 0.7, 0.4]
STARTS = [26.0, 52.0, 78.0]


def ED(x):
    return float(np.interp(x, ED_X, ED_Y))


def ED_elast(x):
    # forma alternativa (sección 7.4): elasticidad de He et al. para x > 0.1
    return ED(x) if x <= 0.1 else ED(0.1) * (x / 0.1) ** -0.72


def EP(p):
    return float(np.interp(p, EP_X, EP_Y))


BASE = dict(
    N=6, p0=2.0, f=0.10, B0=216.0, D0=22.0,
    K0=0.47, a_max=0.9, U0=0.90,
    M_inf=0.9, M0=0.44, M48=0.61, M_speed=1.0,
    g=1.40, delta_h=0.21, delta_ia=0.64,
    r0=0.60, kappa=0.30,
    lam=0.05, mu=0.017,
    tauK=8.0, tauV=4.0,
    alpha=0.5, beta=0.70, gamma=1.0, eta=0.0085,
    r_min=0.0, ai=True, fixK=False, ED=ED,
)


def M_of(t, p):
    # logística que pasa por M(0)=M0 y M(48)=M48 con asíntota M_inf
    c0 = math.log(p["M_inf"] / p["M0"] - 1.0)
    c48 = math.log(p["M_inf"] / p["M48"] - 1.0)
    k = (c0 - c48) / 48.0 * p["M_speed"]
    return p["M_inf"] / (1.0 + math.exp(c0 - k * t))


def run(**over):
    p = dict(BASE, **over)
    N, p0, f, B0 = p["N"], p["p0"], p["f"], p["B0"]
    V0 = N * p0 * (1 - f) * p["ED"](p["D0"] / B0)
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
        e_d = p["ED"](x)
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
        # V5: con N = 0 no hay velocidad de referencia; el término de velocidad vale 0
        vel = V / V0 - 1 if V0 > 0 else 0.0
        Kstar = min(1.0, max(0.0, p["K0"] + p["alpha"] * vel + p["beta"] * M - p["gamma"] * I))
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

NOMBRES = {
    "E0": "E0 Sin IA", "E1": "E1 Adopción libre", "E2": "E2 Revisión obligatoria",
    "E3": "E3 Refactorización 20 %", "E4": "E4 Mejora acelerada",
    "E5": "E5 Mejora sin control", "E6": "E6 Política combinada",
}
# cada escenario conserva color y trazo en todas las figuras
COLOR = {"E0": "#666666", "E1": "#257de0", "E2": "#f47230", "E3": "#00b894",
         "E4": "#f2a600", "E5": "#ee7fac", "E6": "#6a4ce2"}
TRAZO = {"E0": "--", "E1": "-", "E2": "-.", "E3": (0, (6, 2)),
         "E4": "-.", "E5": (0, (1, 1)), "E6": (0, (6, 1, 1, 1, 1, 1))}
TXT, TXT2, GRID = "#191919", "#666666", "#e7e7e7"
OUT = Path(__file__).resolve().parent / "version_5" / "figuras"


def serie(rows, campo):
    return np.array([r[campo] for r in rows])


def duraciones(rows):
    """Semanas desde el inicio de cada proyecto hasta completar sus tareas (nan si no cierra)."""
    t, C = serie(rows, "t"), serie(rows, "C")
    out = []
    for k, ini in enumerate([0.0] + STARTS):
        listo = np.flatnonzero(C >= BASE["B0"] * (k + 1) - 1e-6)
        out.append(t[listo[0]] - ini if len(listo) else math.nan)
    return out


def ventaja(rows, base):
    return serie(rows, "C") - serie(base, "C")


def lineas(ax, res, esc, campo, titulo, ylabel):
    for e in esc:
        ax.plot(serie(res[e], "t"), serie(res[e], campo), color=COLOR[e], ls=TRAZO[e])
    eje_t(ax, titulo, ylabel)


def eje_t(ax, titulo, ylabel):
    for s in STARTS:
        ax.axvline(s, color="#bbbbbb", lw=0.8, zorder=0)
    ax.set(title=titulo, ylabel=ylabel, xlabel="Semana", xlim=(0, T_END))
    ax.set_xticks([0, 26, 52, 78, 104])


def figura(plt, filas, cols, titulo):
    fig, axs = plt.subplots(filas, cols, figsize=(4.4 * cols, 3.3 * filas + 0.9),
                            layout="constrained", squeeze=False)
    fig.suptitle(titulo, fontsize=13, fontweight="bold", color=TXT)
    return fig, axs.ravel()


def leyenda(plt, fig, esc):
    fig.legend([plt.Line2D([], [], color=COLOR[e], ls=TRAZO[e]) for e in esc],
               [NOMBRES[e] for e in esc], loc="outside lower center", ncols=4, handlelength=3.5)


def fig_niveles(plt, res):
    esc = ["E0", "E1"]
    fig, ax = figura(plt, 2, 3, "Niveles del sistema: sin IA y con adopción libre")
    for a, args in zip(ax, [("B", "Backlog B", "tareas"), ("C", "Tareas completadas C", "tareas"),
                            ("D", "Deuda técnica D", "tareas de retrabajo"),
                            ("K", "Confianza en la IA K", "[0, 1]"), ("U", "Comprensión U", "[0, 1]"),
                            ("M", "Capacidad del modelo M (exógena)", "[0, 1]")]):
        lineas(a, res, esc, *args)
    for a in ax[3:]:
        a.set_ylim(0, 1.03)
    leyenda(plt, fig, esc)
    return fig


def fig_bucles(plt, res):
    r = res["E1"]
    t = serie(r, "t")
    fig, ax = figura(plt, 2, 3, "E1: flujos y mecanismos de los bucles")
    paneles = [
        ("R1 y B1: aceleración y freno", "factor",
         [("mult", "Multiplicador IA"), ("ED", "Efecto de la deuda ED")]),
        ("B2: generación y pago de deuda", "tareas/semana", [("Gen", "Generación"), ("Pago", "Pago")]),
        ("R1: confianza y su objetivo", "[0, 1]", [("K", "K"), ("Kstar", "K* (objetivo)")]),
        ("R3: uso de IA y comprensión", "[0, 1]", [("a", "Uso de IA a"), ("U", "Comprensión U")]),
        ("Presión de plazo P", "razón", [("P", "P")]),
        ("Rigor de revisión r", "[0, 1]", [("r", "r")]),
    ]
    for a, (titulo, ylabel, campos) in zip(ax, paneles):
        for (c, nombre), col, ls in zip(campos, ("#257de0", "#f47230"), ("-", "--")):
            a.plot(t, serie(r, c), color=col, ls=ls, label=nombre)
        eje_t(a, titulo, ylabel)
        a.set_ylim(bottom=0)
        if len(campos) > 1:
            a.legend(fontsize=8, loc="best")
    return fig


def fig_escenarios(plt, res):
    esc = list(SCEN)
    fig, ax = figura(plt, 2, 3, "Comparación de escenarios E0–E6")
    for e in esc:
        ax[0].plot(serie(res[e], "t"), ventaja(res[e], res["E0"]), color=COLOR[e], ls=TRAZO[e])
        # solo con backlog pendiente; el último paso de cada proyecto es parcial
        B, Des = serie(res[e], "B"), serie(res[e], "Des")
        ax[1].plot(serie(res[e], "t"), np.where(B - DT * Des > 1e-6, Des, np.nan),
                   color=COLOR[e], ls=TRAZO[e])
    eje_t(ax[0], "Entrega acumulada frente a E0", "tareas de ventaja")
    eje_t(ax[1], "Tasa de desarrollo (con backlog)", "tareas/semana")
    ax[1].set_ylim(bottom=0)
    for a, args in zip(ax[2:], [("D", "Deuda técnica D", "tareas de retrabajo"),
                                ("K", "Confianza K", "[0, 1]"), ("U", "Comprensión U", "[0, 1]"),
                                ("r", "Rigor de revisión r", "[0, 1]")]):
        lineas(a, res, esc, *args)
    leyenda(plt, fig, esc)
    return fig


def fig_h1(plt, res):
    fig, ax = figura(plt, 1, 3, "H1: la forma de ED decide si la ganancia inicial se pierde")
    x = np.linspace(0, 1, 201)
    for nombre, fn, col, ls in (("Tabla (base)", ED, "#257de0", "-"),
                                ("Elasticidad −0,72 (He et al.)", ED_elast, "#f47230", "--")):
        e0, _ = run(ED=fn, **SCEN["E0"])
        e1, _ = run(ED=fn)
        t = serie(e1, "t")
        dif = ventaja(e1, e0)
        ax[0].plot(x, [fn(v) for v in x], color=col, ls=ls, label=nombre)
        ax[1].plot(t, dif, color=col, ls=ls)
        ax[2].plot(t, serie(e1, "D"), color=col, ls=ls)
        cruce = np.flatnonzero((t > 1) & (dif < -0.5))
        if len(cruce):
            i = cruce[0]
            ax[1].plot(t[i], dif[i], "o", ms=8, color=col, mec="white", mew=2)
            ax[1].annotate(f"cruce: semana {t[i]:g}", (t[i], dif[i]), xytext=(-4, -30), ha="center",
                           textcoords="offset points", fontsize=8, color=TXT)
    ax[0].set(title="Efecto de la deuda ED", xlabel="D / B0", ylabel="factor", ylim=(0, 1.03))
    ax[1].axhline(0, color=TXT2, lw=1)
    eje_t(ax[1], "Entrega acumulada: E1 − E0", "tareas")
    eje_t(ax[2], "Deuda técnica en E1", "tareas de retrabajo")
    fig.legend(*ax[0].get_legend_handles_labels(), loc="outside lower center", ncols=2)
    return fig


def fig_h2(plt, res):
    fig, ax = figura(plt, 1, 2, "H2: herencia de la deuda entre proyectos")
    for e in SCEN:
        ax[0].plot(range(1, 5), duraciones(res[e]), color=COLOR[e], ls=TRAZO[e], marker="o", ms=5)
        ax[1].plot(range(1, 5), [at(res[e], s)["D"] for s in [0.0] + STARTS],
                   color=COLOR[e], ls=TRAZO[e], marker="o", ms=5)
    ax[0].set(title="Duración de cada proyecto", ylabel="semanas")
    ax[1].set(title="Deuda heredada al iniciar", ylabel="tareas de retrabajo")
    for a in ax:
        a.set(xlabel="Proyecto", xticks=range(1, 5), ylim=(0, None))
    leyenda(plt, fig, list(SCEN))
    return fig


def fig_h3(plt, res):
    esc = ["E1", "E4", "E5"]
    fig, ax = figura(plt, 2, 2, "H3: mejor modelo, confianza y revisión")
    for a, args in zip(ax, [("M", "Capacidad del modelo M", "[0, 1]"), ("K", "Confianza K", "[0, 1]"),
                            ("r", "Rigor de revisión r", "[0, 1]"),
                            ("D", "Deuda técnica D", "tareas de retrabajo")]):
        lineas(a, res, esc, *args)
        a.set_ylim(bottom=0)
    leyenda(plt, fig, esc)
    return fig


def fig_h4(plt, res):
    esc = ["E1", "E2", "E3", "E6"]
    fig, ax = figura(plt, 2, 2, "H4: efecto de las políticas de control")
    for e in esc:
        ax[0].plot(serie(res[e], "t"), ventaja(res[e], res["E0"]), color=COLOR[e], ls=TRAZO[e])
    eje_t(ax[0], "Entrega acumulada frente a E0", "tareas de ventaja")
    for a, args in zip(ax[1:], [("D", "Deuda técnica D", "tareas de retrabajo"),
                                ("ED", "Efecto de la deuda ED", "factor"),
                                ("U", "Comprensión U", "[0, 1]")]):
        lineas(a, res, esc, *args)
        a.set_ylim(bottom=0)
    leyenda(plt, fig, esc)
    return fig


def fig_barrido_f(plt, res):
    fs = np.arange(0, 0.301, 0.05)
    fig, ax = figura(plt, 1, 3, "Barrido del presupuesto de refactorización f")
    for nombre, fn, col, ls in (("Tabla (base)", ED, "#257de0", "-"),
                                ("Elasticidad −0,72 (He et al.)", ED_elast, "#f47230", "--")):
        corridas = [run(f=f, ED=fn)[0] for f in fs]
        ys = ([r[-1]["C"] for r in corridas], [sum(duraciones(r)) for r in corridas],
              [r[-1]["D"] for r in corridas])
        for a, y in zip(ax, ys):
            a.plot(fs * 100, y, color=col, ls=ls, marker="o", ms=5, label=nombre)
    ax[0].set(title=f"Entrega a la semana 104 (tope {4 * BASE['B0']:g})", ylabel="tareas")
    ax[1].set(title="Duración total (solo si cierran los 4)", ylabel="semanas")
    ax[2].set(title="Deuda en la semana 104", ylabel="tareas de retrabajo")
    for a in ax:
        a.set(xlabel="f (% de la capacidad)", ylim=(0, None))
    fig.legend(*ax[0].get_legend_handles_labels(), loc="outside lower center", ncols=2)
    return fig


def monte_carlo(n=200, semilla=104):
    """E0 y E1 con los mismos sorteos uniformes en los rangos de la tabla 13."""
    rng = np.random.default_rng(semilla)
    rangos = dict(g=(-0.86, 2.5), p0=(1.6, 2.6), D0=(11, 43), K0=(0.33, 0.55), a_max=(0.8, 1.0),
                  r0=(0.45, 0.81), kappa=(0.15, 0.6), f=(0.04, 0.25), U0=(0.67, 1.0), tauK=(4, 26),
                  lam=(0.03, 0.12), mu=(0.009, 0.034), alpha=(0.25, 0.75), gamma=(0.5, 1.5),
                  beta=(0.5, 0.8))
    pares = []
    for _ in range(n):
        p = {k: rng.uniform(*v) for k, v in rangos.items()}
        p["delta_ia"] = rng.uniform(1.3, 1.75) * BASE["delta_h"] / (1 - BASE["M0"])
        p["ED"] = ED if rng.random() < 0.5 else ED_elast
        pares.append((run(**dict(p, **SCEN["E0"]))[0], run(**p)[0]))
    return pares


def cumple_h1(e0, e1):
    # gana en las primeras 26 semanas y queda por debajo antes de la 104
    t, dif = serie(e1, "t"), ventaja(e1, e0)
    gana = np.flatnonzero((t <= 26) & (dif > 0.5))
    return bool(len(gana)) and bool(np.any(dif[gana[0]:-1] < -0.5))


def fig_monte_carlo(plt, res):
    pares = monte_carlo()
    t = serie(pares[0][0], "t")
    h1 = 100 * np.mean([cumple_h1(*par) for par in pares])
    fig, ax = figura(plt, 1, 3, f"Monte Carlo ({len(pares)} corridas): H1 se cumple en {h1:.0f} %")
    bandas = [([ventaja(e1, e0) for e0, e1 in pares], "Entrega acumulada: E1 − E0", "tareas"),
              ([serie(e1, "D") for _, e1 in pares], "Deuda técnica en E1", "tareas de retrabajo")]
    for a, (datos, titulo, ylabel) in zip(ax, bandas):
        lo, med, hi = np.percentile(datos, [5, 50, 95], axis=0)
        a.fill_between(t, lo, hi, color=COLOR["E1"], alpha=0.2, lw=0, label="Banda del 90 %")
        a.plot(t, med, color=COLOR["E1"], label="Mediana")
        eje_t(a, titulo, ylabel)
        a.legend(fontsize=8, loc="upper left")
    ax[0].axhline(0, color=TXT2, lw=1)
    # un proyecto sin cerrar cuenta como infinito para no sesgar los percentiles hacia abajo
    for j, (e, dx) in enumerate((("E0", -0.1), ("E1", 0.1))):
        d = np.array([duraciones(par[j]) for par in pares])
        d[np.isnan(d)] = np.inf
        lo, med, hi = np.percentile(d, [5, 50, 95], axis=0, method="nearest")
        x = np.arange(1, 5) + dx
        ax[2].vlines(x, lo, np.minimum(hi, 200), color=COLOR[e], lw=2)
        ax[2].plot(x, med, "o", ms=7, color=COLOR[e], label=NOMBRES[e])
        sin_cerrar = ~np.isfinite(hi)
        ax[2].plot(x[sin_cerrar], np.full(sin_cerrar.sum(), 73), "^", ms=7, color=COLOR[e])
    ax[2].axhline(26, color=TXT2, lw=1)
    ax[2].set(title="Duración (banda 90 %)", xlabel="Proyecto (▲ = percentil 95 no cierra)",
              ylabel="semanas", xticks=range(1, 5), ylim=(0, 75))
    ax[2].legend(fontsize=8, loc="lower left")
    return fig


ESTILO = {
    "font.size": 9, "axes.edgecolor": "#bbbbbb", "axes.labelcolor": TXT2, "text.color": TXT,
    "xtick.color": TXT2, "ytick.color": TXT2, "axes.grid": True, "axes.grid.axis": "y",
    "grid.color": GRID, "axes.spines.top": False, "axes.spines.right": False,
    "axes.titlesize": 10, "axes.titleweight": "bold", "legend.frameon": False,
    "axes.axisbelow": True, "lines.linewidth": 2,
}
FIGURAS = [("01_niveles", fig_niveles), ("02_bucles", fig_bucles), ("03_escenarios", fig_escenarios),
           ("04_H1_forma_ED", fig_h1), ("05_H2_herencia", fig_h2), ("06_H3_capacidad", fig_h3),
           ("07_H4_politicas", fig_h4), ("08_barrido_f", fig_barrido_f),
           ("09_monte_carlo", fig_monte_carlo)]


def graficar(mostrar=True):
    import matplotlib
    if not mostrar:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update(ESTILO)
    OUT.mkdir(exist_ok=True)
    res = {e: run(**cfg)[0] for e, cfg in SCEN.items()}
    for nombre, fn in FIGURAS:
        fn(plt, res).savefig(OUT / f"{nombre}.png", dpi=150)
    print(f"{len(FIGURAS)} gráficas guardadas en {OUT}")
    if mostrar:
        plt.show()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("escenarios", nargs="*", metavar="ESC", help="E0 a E6 (todos por defecto)")
    ap.add_argument("--no-mostrar", action="store_true", help="solo guardar las gráficas")
    args = ap.parse_args()
    which = args.escenarios or list(SCEN)
    if any(e not in SCEN for e in which):
        ap.error("escenarios válidos: " + " ".join(SCEN))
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
    graficar(mostrar=not args.no_mostrar)
