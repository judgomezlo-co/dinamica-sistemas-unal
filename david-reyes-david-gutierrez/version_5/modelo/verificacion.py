# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "matplotlib"]
# ///
"""Verificaciones y análisis estructurales de la versión 5.

Uso:  uv run verificacion.py   (o python3 verificacion.py)

Calcula y grafica:
  11  modo de referencia (patrón esperado del problema en el tiempo)
  12  dominancia de bucles: R1 (multiplicador IA) frente a B1 (freno de la deuda)
  13  umbral de la deuda: índice Phi = (1-f)·mult·delta_ef·(1-r)/f
  14  comprobaciones: paso de integración, equilibrio de la comprensión U*, condiciones extremas
Imprime además las cifras que cita el documento V5 y la tabla de predicciones
para la sustentación (I3).
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import modelo as m

S = m.serie


def titulo(t):
    print(f"\n### {t}")


def delta_ef(r, p=m.BASE):
    """Deuda por tarea antes de revisión (mezcla manual / IA)."""
    return p["delta_h"] * (1 - r["a"]) + p["delta_ia"] * (1 - r["M"]) * r["a"]


def phi(r, f, p=m.BASE):
    """Índice de deuda: >1 la deuda crece mientras hay backlog, <1 baja."""
    return (1 - f) * r["mult"] * delta_ef(r, p) * (1 - r["r"]) / f


def con_backlog(rows):
    return np.array([x["B"] - m.DT * x["Des"] > 1e-6 for x in rows])


# ------------------------------------------------------------------ figuras
def fig_referencia():
    t = np.linspace(0, 104, 417)
    sin_ia = np.ones_like(t)
    con_ia = 1 + 0.4 * (1 - np.exp(-t / 3)) * np.exp(-t / 20) - 0.35 * (1 - np.exp(-t / 35))
    deuda_ia = 1 + 2.2 * (1 - np.exp(-t / 45))
    fig, ax = m.figura(plt, 1, 2, "Modo de referencia: el patrón que el modelo debe explicar")
    ax[0].plot(t, sin_ia, color=m.COLOR["E0"], ls="--", label="Equipo sin IA")
    ax[0].plot(t, con_ia, color=m.COLOR["E1"], label="Equipo con IA, revisión baja")
    ax[0].annotate("ganancia inicial\n(R1 domina)", (8, con_ia[32]), xytext=(20, 1.4),
                   fontsize=8, arrowprops=dict(arrowstyle="->", color=m.TXT2))
    ax[0].annotate("caída bajo la línea base\n(B1 domina)", (80, con_ia[320]), xytext=(36, 0.55),
                   fontsize=8, arrowprops=dict(arrowstyle="->", color=m.TXT2))
    ax[0].set(title="Velocidad de entrega relativa", ylabel="relativa a sin IA (adim.)",
              xlabel="Semana", xlim=(0, 104), ylim=(0.5, 1.6))
    ax[1].plot(t, np.ones_like(t), color=m.COLOR["E0"], ls="--")
    ax[1].plot(t, deuda_ia, color=m.COLOR["E1"])
    ax[1].set(title="Deuda técnica relativa", ylabel="relativa al inicio (adim.)",
              xlabel="Semana", xlim=(0, 104), ylim=(0, 3.5))
    for a in ax:
        a.set_xticks([0, 26, 52, 78, 104])
    fig.legend(*ax[0].get_legend_handles_labels(), loc="outside lower center", ncols=2)
    fig.text(0.5, 0.005, "Curvas estilizadas, no simuladas: He et al. (2026) observan velocidad que sube y se "
             "disipa en ~2 meses y deuda que persiste y frena la velocidad.", ha="center", fontsize=7,
             color=m.TXT2)
    return fig


def fig_dominancia():
    fig, ax = m.figura(plt, 1, 2, "Dominancia R1 frente a B1 en E1: ¿la IA acelera más de lo que frena la deuda?")
    for a, (nombre, fn) in zip(ax, (("tabla ED base", m.ED), ("elasticidad −0,72", m.ED_elast))):
        e0, _ = m.run(ED=fn, **m.SCEN["E0"])
        e1, _ = m.run(ED=fn)
        t = S(e1, "t")
        mult = S(e1, "mult")
        freno = S(e1, "ED") / S(e0, "ED")
        neto = mult * freno
        a.plot(t, mult, color="#257de0", label="R1: multiplicador IA (1 + g·a·M)")
        a.plot(t, freno, color="#f47230", ls="--", label="B1: E_D(E1) / E_D(E0)")
        a.plot(t, neto, color=m.TXT, lw=2.4, label="Neto = R1 × B1")
        a.axhline(1, color=m.TXT2, lw=1)
        a.fill_between(t, 1, neto, where=neto < 1, color="#f47230", alpha=0.15, lw=0)
        cruce = np.flatnonzero((t > 5) & (neto < 1))
        if len(cruce):
            i = cruce[0]
            a.plot(t[i], neto[i], "o", ms=7, color="#f47230", mec="white", mew=2)
            a.annotate(f"B1 domina desde\nla semana {t[i]:g}".replace(".", ","), (t[i], neto[i]),
                       xytext=(30, 45), textcoords="offset points", fontsize=8,
                       arrowprops=dict(arrowstyle="->", color=m.TXT2))
        m.eje_t(a, f"Con {nombre}", "factor sobre la capacidad (adim.)")
        a.set_ylim(0.3, 2.1)
    fig.legend(*ax[0].get_legend_handles_labels(), loc="outside lower center", ncols=3)
    return fig


def fig_umbral(res):
    fig, ax = m.figura(plt, 1, 2, "Umbral de la deuda: Φ = (1−f)·mult·δ_ef·(1−r) / f")
    for e in m.SCEN:
        rows = res[e]
        f = 0.20 if e in ("E3", "E6") else m.BASE["f"]
        v = np.array([phi(x, f) for x in rows])
        v[~con_backlog(rows)] = np.nan
        ax[0].plot(S(rows, "t"), v, color=m.COLOR[e], ls=m.TRAZO[e])
    ax[0].axhline(1, color=m.TXT, lw=1.2)
    ax[0].text(66, 1.22, "Φ = 1: la deuda\nno cambia", fontsize=8, color=m.TXT)
    m.eje_t(ax[0], "Φ por escenario (solo con backlog)", "Φ (adim.)")
    ax[0].set_ylim(0, 2.4)
    # Φ inicial frente a f en E1, con su umbral analítico
    r0 = m.run()[0][0]
    fs = np.linspace(0.02, 0.4, 200)
    ax[1].plot(fs * 100, [phi(r0, f) for f in fs], color=m.COLOR["E1"])
    x = r0["mult"] * delta_ef(r0) * (1 - r0["r"])
    fstar = x / (1 + x)
    ax[1].axhline(1, color=m.TXT, lw=1.2)
    ax[1].axvline(fstar * 100, color=m.TXT2, ls=":")
    ax[1].annotate(f"f* = {fstar * 100:.1f} %", (fstar * 100, 1), xytext=(10, 30),
                   textcoords="offset points", fontsize=9, arrowprops=dict(arrowstyle="->"))
    ax[1].set(title="E1 en t = 0: Φ según el presupuesto f", xlabel="f (% de la capacidad)",
              ylabel="Φ (adim.)", ylim=(0, 3))
    m.leyenda(plt, fig, list(m.SCEN))
    return fig


def fig_comprobaciones():
    fig, ax = m.figura(plt, 1, 3, "Comprobaciones de la simulación")
    # (a) paso de integración
    dt0 = m.DT
    for dt, col, ls in ((1.0, "#ee7fac", ":"), (0.5, "#f2a600", "-."), (0.25, "#257de0", "-"),
                        (0.125, m.TXT, (0, (2, 2)))):
        m.DT = dt
        rows = m.run()[0]
        ax[0].plot(S(rows, "t"), S(rows, "D"), color=col, ls=ls, label=f"Δt = {dt:g}")
    m.DT = dt0
    m.eje_t(ax[0], "Paso de integración: deuda en E1", "tareas de retrabajo")
    ax[0].legend(fontsize=8)
    # (b) U frente a su equilibrio U*
    rows = m.run()[0]
    p = m.BASE
    a, r = S(rows, "a"), S(rows, "r")
    ustar = p["lam"] * (1 - a) / (p["lam"] * (1 - a) + p["mu"] * a * (1 - r))
    ax[1].plot(S(rows, "t"), S(rows, "U"), color="#257de0", label="U simulada")
    ax[1].plot(S(rows, "t"), ustar, color="#f47230", ls="--", label="U* = λ(1−a) / [λ(1−a) + μa(1−r)]")
    m.eje_t(ax[1], "Equilibrio de la comprensión en E1", "U (adim., 0 a 1)")
    ax[1].set_ylim(0.5, 1.02)
    ax[1].legend(fontsize=8, loc="lower left")
    # (c) condiciones extremas
    casos = [("E0 (sin IA)", dict(**m.SCEN["E0"]), m.COLOR["E0"], "--"),
             ("a_max = 0, K fijo", dict(a_max=0.0, fixK=True), "#00b894", ":"),
             ("f = 1 (solo refactorizar)", dict(f=1.0), "#6a4ce2", "-"),
             ("r mínimo = 1 (revisión perfecta)", dict(r_min=1.0), "#f47230", "-."),
             ("N ≈ 0", dict(N=1e-9), "#f2a600", (0, (1, 1)))]
    for nombre, over, col, ls in casos:
        rows = m.run(**over)[0]
        ax[2].plot(S(rows, "t"), S(rows, "D"), color=col, ls=ls, label=nombre)
    m.eje_t(ax[2], "Condiciones extremas: deuda", "tareas de retrabajo")
    ax[2].set_ylim(bottom=-1)
    ax[2].legend(fontsize=7)
    return fig


# ------------------------------------------------------------------ cifras
def cifras(res):
    titulo("Φ en t = 0 y umbral f*")
    for e, rows in res.items():
        f = 0.20 if e in ("E3", "E6") else m.BASE["f"]
        x = rows[0]
        print(f"{e}: mult={x['mult']:.3f} delta_ef={delta_ef(x):.3f} r={x['r']:.3f} Phi0={phi(x, f):.3f}")
    x = res["E1"][0]
    xx = x["mult"] * delta_ef(x) * (1 - x["r"])
    print(f"E1 f* = {xx / (1 + xx):.4f}")
    titulo("Coincidencia del signo de dD/dt con el de Φ − 1 (con backlog y pago no topado)")
    for e, rows in res.items():
        f = 0.20 if e in ("E3", "E6") else m.BASE["f"]
        ok = tot = 0
        for x in rows:
            if x["B"] - m.DT * x["Des"] > 1e-6 and x["Pago"] < x["D"] / m.DT - 1e-9 and abs(phi(x, f) - 1) > 1e-3:
                tot += 1
                ok += np.sign(x["Gen"] - x["Pago"]) == np.sign(phi(x, f) - 1)
        print(f"{e}: {ok}/{tot}")
    titulo("Dominancia R1/B1: primera semana con neto < 1")
    for nombre, fn in (("tabla", m.ED), ("elasticidad", m.ED_elast)):
        e0, e1 = m.run(ED=fn, **m.SCEN["E0"])[0], m.run(ED=fn)[0]
        t = S(e1, "t")
        neto = S(e1, "mult") * S(e1, "ED") / S(e0, "ED")
        c = np.flatnonzero((t > 5) & (neto < 1))
        print(nombre, "neto min %.3f max %.3f" % (neto.min(), neto.max()),
              "primer neto<1:", t[c[0]] if len(c) else "nunca",
              "| neto en 26/52/104: %.2f %.2f %.2f" % tuple(neto[[104, 208, 416]]))
    titulo("Equilibrio de U en E1")
    rows = res["E1"]
    p = m.BASE
    for tt in (26, 52, 104):
        x = m.at(rows, tt)
        us = p["lam"] * (1 - x["a"]) / (p["lam"] * (1 - x["a"]) + p["mu"] * x["a"] * (1 - x["r"]))
        print(f"t={tt}: U={x['U']:.3f} U*={us:.3f}")
    titulo("Presión: semanas con P > 1 (R2 activo)")
    for nombre, fn in (("tabla", m.ED), ("elasticidad", m.ED_elast)):
        for e in m.SCEN:
            rows = m.run(ED=fn, **m.SCEN[e])[0]
            P = S(rows, "P")
            print(f"{nombre} {e}: Pmax={P.max():.2f} semanas P>1: {np.sum(P > 1.0001) * m.DT:.2f}")
    titulo("Condiciones extremas")
    for nombre, over in (("a_max=0 K fijo", dict(a_max=0.0, fixK=True)), ("f=1", dict(f=1.0)),
                         ("r_min=1", dict(r_min=1.0)), ("N=0", dict(N=0)), ("D0=0", dict(D0=0.0)),
                         ("g=0", dict(g=0.0)), ("delta=0", dict(delta_h=0.0, delta_ia=0.0))):
        rows = m.run(**over)[0]
        print(f"{nombre}: C104={rows[-1]['C']:.1f} Dmin={min(S(rows, 'D')):.2f} Dmax={max(S(rows, 'D')):.1f} "
              f"D104={rows[-1]['D']:.2f} Gen max={max(S(rows, 'Gen')):.3f} "
              f"U∈[{min(S(rows, 'U')):.2f},{max(S(rows, 'U')):.2f}] K∈[{min(S(rows, 'K')):.2f},{max(S(rows, 'K')):.2f}]")
    titulo("Paso de integración: E1 con Δt 1, 0.5, 0.25, 0.125")
    dt0 = m.DT
    for dt in (1.0, 0.5, 0.25, 0.125):
        m.DT = dt
        rows = m.run()[0]
        print(f"dt={dt}: D104={rows[-1]['D']:.2f} Dmax={max(S(rows, 'D')):.2f} dur={m.duraciones(rows)}")
    m.DT = dt0


PRED = [
    ("f 0,10 → 0,15", dict(f=0.15)),
    ("f 0,10 → 0,05", dict(f=0.05)),
    ("κ 0,3 → 0,6", dict(kappa=0.6)),
    ("δIA 0,64 → 0,32", dict(delta_ia=0.32)),
    ("δIA 0,64 → 0,96", dict(delta_ia=0.96)),
    ("g 1,4 → 0,7", dict(g=0.7)),
    ("g 1,4 → 2,1", dict(g=2.1)),
    ("τK 8 → 4", dict(tauK=4.0)),
    ("τK 8 → 16", dict(tauK=16.0)),
    ("D0 22 → 43", dict(D0=43.0)),
    ("μ 0,017 → 0,034", dict(mu=0.034)),
    ("λ 0,05 → 0,10", dict(lam=0.10)),
    ("r0 0,6 → 0,8", dict(r0=0.8)),
    ("piso r 0 → 0,5", dict(r_min=0.5)),
    ("M constante", dict(M_speed=0.0)),
    ("γ 1 → 3", dict(gamma=3.0)),
]


def predicciones():
    titulo("Predicciones para la sustentación (E1, tabla ED): base y cambios")
    base = m.run()[0]

    def resumen(rows, f, p=m.BASE):
        d = m.duraciones(rows)
        e0 = m.run(**m.SCEN["E0"])[0]
        dif = m.ventaja(rows, e0)
        return (phi(rows[0], f, p), rows[-1]["D"], max(S(rows, "D")), sum(d), rows[-1]["C"],
                rows[-1]["U"], rows[-1]["K"], np.mean(S(rows, "r")), dif.max())

    fmt = "{:22s} Φ0={:.2f} D104={:6.1f} Dmax={:6.1f} dur={:7.2f} C={:4.0f} U={:.2f} K={:.2f} rmed={:.3f} ventmax={:.0f}"
    print(fmt.format("base", *resumen(base, m.BASE["f"])))
    for nombre, over in PRED:
        rows = m.run(**over)[0]
        print(fmt.format(nombre, *resumen(rows, over.get("f", m.BASE["f"]), dict(m.BASE, **over))))


if __name__ == "__main__":
    plt.rcParams.update(m.ESTILO)
    res = {e: m.run(**cfg)[0] for e, cfg in m.SCEN.items()}
    for nombre, fig in (("11_modo_referencia", fig_referencia()), ("12_dominancia", fig_dominancia()),
                        ("13_umbral_deuda", fig_umbral(res)), ("14_comprobaciones", fig_comprobaciones())):
        fig.savefig(m.OUT / f"{nombre}.png", dpi=150)
    cifras(res)
    predicciones()
