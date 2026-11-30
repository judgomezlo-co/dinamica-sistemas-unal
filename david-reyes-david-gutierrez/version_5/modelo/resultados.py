# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "matplotlib"]
# ///
"""Cifras de la sección de resultados del documento V5.

Uso:  uv run resultados.py
Corre los experimentos de la sección 5.2 y las pruebas numéricas de la 6.4
con modelo.py, e imprime las cifras que cita el documento. Guarda la
figura 10 (sensibilidad) en version_5/figuras/.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import modelo as m

FORMAS = {"tabla": m.ED, "elasticidad": m.ED_elast}


def escenarios(**over):
    return {e: m.run(**dict(over, **cfg))[0] for e, cfg in m.SCEN.items()}


def dur(rows):
    return [float(np.nan_to_num(d, nan=np.inf)) for d in m.duraciones(rows)]


def fin(rows, campo):
    return rows[-1][campo]


def h2(res):
    crece = [all(np.diff(dur(res[e])) > 0) if np.all(np.isfinite(dur(res[e]))) else
             all(a < b or (a == b == np.inf) for a, b in zip(dur(res[e]), dur(res[e])[1:]))
             for e in ("E1", "E0")]
    return crece[0] and not crece[1]


def titulo(t):
    print(f"\n### {t}")


def validacion():
    titulo("Validación numérica")
    base = escenarios()
    m.DT = 0.125
    fino = escenarios()
    m.DT = 0.25
    for e in m.SCEN:
        dd = max(abs(a - b) for a, b in zip(dur(base[e]), dur(fino[e])))
        dif_D = max(abs(a["D"] - m.at(fino[e], a["t"])["D"]) for a in base[e])
        dif_C = max(abs(a["C"] - m.at(fino[e], a["t"])["C"]) for a in base[e])
        print(f"dt 0.25 vs 0.125 {e}: dur {dd:.3f} sem, max|dD| {dif_D:.2f}, max|dC| {dif_C:.2f}")
    sin_ia, _ = m.run(a_max=0.0)
    print("a_max=0 reproduce E0 en B,C,D,U:",
          all(abs(a[c] - b[c]) < 1e-9 for a, b in zip(sin_ia, base["E0"]) for c in "BCDU"))
    print("a_max=0 con K libre: D=%.1f (E0 %.1f), K=%.2f, r=%.2f (E0 %.2f), dur %s" % (
        fin(sin_ia, "D"), fin(base["E0"], "D"), fin(sin_ia, "K"), fin(sin_ia, "r"),
        fin(base["E0"], "r"), dur(sin_ia)))
    sin_ia, _ = m.run(a_max=0.0, fixK=True)
    print("a_max=0 con K fijo reproduce E0:",
          all(abs(a[c] - b[c]) < 1e-9 for a, b in zip(sin_ia, base["E0"]) for c in "BCDU"))
    try:
        m.run(N=0)
        print("N=0: corre")
    except ZeroDivisionError:
        print("N=0: indeterminado (V/V0 = 0/0)")
    chico, _ = m.run(N=1e-9)
    print(f"N->0: C(104)={fin(chico, 'C'):.2g}, Gen max={max(r['Gen'] for r in chico):.2g}")
    print(f"a(0)={base['E1'][0]['a']:.3f} a(48)={m.at(base['E1'], 48)['a']:.3f}")
    for e in ("E0", "E1"):
        act = [r for r in base[e] if r["B"] > 1e-6]
        print(f"{e}: P max={max(r['P'] for r in base[e]):.2f} r min={min(r['r'] for r in act):.2f}")
    e1 = base["E1"]
    print("E1 mult 0/104: %.2f %.2f | ED 0/104: %.2f %.2f | producto: %.2f %.2f" % (
        e1[0]["mult"], e1[-1]["mult"], e1[0]["ED"], e1[-1]["ED"],
        e1[0]["mult"] * e1[0]["ED"], e1[-1]["mult"] * e1[-1]["ED"]))
    print("E1 a en sem 20 y 26: %.2f %.2f" % (m.at(e1, 20)["a"], m.at(e1, 26)["a"]))


def tablas():
    for nombre, fn in FORMAS.items():
        titulo(f"Escenarios con ED = {nombre}")
        res = escenarios(ED=fn)
        for e, rows in res.items():
            dif, t = m.ventaja(rows, res["E0"]), m.serie(rows, "t")
            c = np.flatnonzero((t > 1) & (dif < -0.5))
            print(e, dur(rows), "suma %.2f" % sum(dur(rows)), "C=%.0f Dp=%.1f D=%.1f K=%.2f U=%.2f r=%.2f" % (
                fin(rows, "C"), max(r["D"] for r in rows), fin(rows, "D"), fin(rows, "K"),
                fin(rows, "U"), fin(rows, "r")),
                f"max ventaja {dif.max():.0f} (sem {t[dif.argmax()]:g})",
                f"cruce {t[c[0]]:g}" if len(c) else "sin cruce",
                "D inicio", [round(m.at(rows, s)["D"], 1) for s in (0, 26, 52, 78)],
                "Dmedia %.1f rmedia %.3f Kmedia %.3f" % tuple(
                    np.mean(m.serie(rows, v)) for v in ("D", "r", "K")))
        print("H2:", h2(res))
    titulo("M constante (M_speed=0): efecto de la deuda sin mejora del modelo")
    for nombre, fn in FORMAS.items():
        r = escenarios(ED=fn)
        c = m.run(ED=fn, M_speed=0.0)[0]
        print(nombre, "E1 M cte", dur(c), "D104 %.1f" % fin(c, "D"), "| E0", dur(r["E0"]))


SENS = ["delta_ia", "tauK", "kappa", "g", "f"]


def sensibilidad():
    titulo("Sensibilidad univariada ±50 %")
    datos = {}
    for nombre, fn in FORMAS.items():
        for k in [None] + SENS:
            for factor in ([1.0] if k is None else [0.5, 1.5]):
                over = {} if k is None else {k: m.BASE[k] * factor}
                res = escenarios(ED=fn, **over)
                D = {e: fin(r, "D") for e, r in res.items()}
                T = {e: sum(dur(r)) for e, r in res.items()}
                C = {e: fin(r, "C") for e, r in res.items()}
                h4 = all(T[e] < T["E1"] or (np.isinf(T["E1"]) and np.isinf(T[e]) and C[e] > C["E1"])
                         for e in ("E2", "E3", "E6")) and all(D[e] < D["E1"] or D[e] < 1
                                                              for e in ("E2", "E3", "E6"))
                datos[nombre, k, factor] = (D["E1"], C["E1"])
                print(f"{nombre:12s} {k or 'base':9s} x{factor}: D1={D['E1']:6.1f} D4={D['E4']:6.1f} "
                      f"D5={D['E5']:6.1f} C1={C['E1']:.0f} C0={C['E0']:.0f} T1={T['E1']:.1f} T0={T['E0']:.1f}"
                      f" | H1={m.cumple_h1(res['E0'], res['E1'])} H2={h2(res)} E4>E1={D['E4'] > D['E1']}"
                      f" E5>E4={D['E5'] > D['E4'] + 0.5} E5>E1={D['E5'] > D['E1'] + 0.5} H4={h4}")
    return datos


def fig_sensibilidad(datos):
    plt.rcParams.update(m.ESTILO)
    fig, ax = m.figura(plt, 1, 2, "Sensibilidad univariada de E1 (±50 %)")
    nombres = {"delta_ia": "δIA", "tauK": "τK", "kappa": "κ", "g": "g", "f": "f"}
    for a, (forma, i, tit, xl) in zip(ax, (("tabla", 0, "Deuda en la semana 104 (tabla ED)", "tareas de retrabajo"),
                                           ("elasticidad", 1, "Entrega en la semana 104 (elasticidad)", "tareas"))):
        base = datos[forma, None, 1.0][i]
        for y, k in enumerate(SENS[::-1]):
            lo, hi = datos[forma, k, 0.5][i], datos[forma, k, 1.5][i]
            a.plot([lo, hi], [y, y], color="#bbbbbb", lw=2, zorder=1)
            a.plot(lo, y, "o", ms=8, color="#f47230", label="−50 %" if y == 0 else None)
            a.plot(hi, y, "s", ms=8, color="#257de0", label="+50 %" if y == 0 else None)
        a.axvline(base, color=m.TXT2, lw=1)
        a.set(title=tit, xlabel=xl, yticks=range(len(SENS)), yticklabels=[nombres[k] for k in SENS[::-1]])
        a.grid(axis="y", visible=False)
        a.grid(axis="x", visible=True)
    fig.legend(*ax[0].get_legend_handles_labels(), loc="outside lower center", ncols=2)
    fig.savefig(m.OUT / "10_sensibilidad.png", dpi=150)


def montecarlo():
    titulo("Monte Carlo, 200 corridas")
    # copias que no dependen de los nombres globales del módulo, que aquí se sustituyen
    tabla = m.ED

    def elast(x):
        return tabla(x) if x <= 0.1 else tabla(0.1) * (x / 0.1) ** -0.72

    todas = [("mezcla 50/50", tabla, elast), ("solo tabla", tabla, tabla),
             ("solo elasticidad", elast, elast)]
    for nombre, a, b in todas:
        m.ED, m.ED_elast, orig = a, b, (m.ED, m.ED_elast)
        # mismas semillas en las tres variantes: solo cambia la forma de ED
        for s in (104, 1, 2, 3, 4):
            pares = m.monte_carlo(semilla=s)
            h1 = 100 * np.mean([m.cumple_h1(*p) for p in pares])
            r2 = 100 * np.mean([h2(dict(E0=x, E1=y)) for x, y in pares])
            print(f"{nombre} semilla {s}: H1 {h1:.1f} %  H2 {r2:.1f} %", end="")
            if s == 104:
                d = np.array([[dur(x), dur(y)] for x, y in pares])
                print("\n  cierran los 4: E0 %.0f %%, E1 %.0f %%" % tuple(
                    100 * np.mean(np.isfinite(d).all(axis=2), axis=0)), end="")
                for j, e in enumerate(("E0", "E1")):
                    print(f"\n  {e} dur p5/50/95:", np.percentile(
                        d[:, j], [5, 50, 95], axis=0, method="nearest").T.tolist(), end="")
                vd = np.percentile([m.ventaja(y, x)[-1] for x, y in pares], [5, 50, 95])
                print("\n  E1-E0 en 104 p5/50/95:", vd.round(0), " D E1 104:", np.percentile(
                    [fin(y, "D") for _, y in pares], [5, 50, 95]).round(1), end="")
                print("\n  gana en 26 sem: %.0f %%, D(104)>D0: %.0f %%" % (
                    100 * np.mean([max(m.ventaja(y, x)[:105]) > 0.5 for x, y in pares]),
                    100 * np.mean([fin(y, "D") > y[0]["D"] for _, y in pares])), end="")
            print()
        m.ED, m.ED_elast = orig


def barrido():
    titulo("Barrido de f (E1)")
    for nombre, fn in FORMAS.items():
        for f in np.arange(0, 0.301, 0.05):
            r = m.run(f=f, ED=fn)[0]
            print(f"{nombre} f={f:.2f}: C={fin(r, 'C'):.0f} dur={sum(dur(r)):.2f} D={fin(r, 'D'):.1f}")


if __name__ == "__main__":
    validacion()
    tablas()
    fig_sensibilidad(sensibilidad())
    barrido()
    montecarlo()
