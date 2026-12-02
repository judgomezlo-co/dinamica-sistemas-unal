"""
MODELO DE DINAMICA DE SISTEMAS - VitaMayor
Pregunta: como influye el seguimiento periodico con VitaMayor en la deteccion
temprana de riesgos en adultos mayores a lo largo del tiempo?

Unidades: personas (p), meses (mes). Metodo: Euler explicito, dt en meses.

USO
  python modelo_vitamayor.py                 -> verificaciones + escenarios + sensibilidad (PNG en ./salidas)
  python modelo_vitamayor.py --live          -> ventana con sliders para cambiar parametros en vivo
  python modelo_vitamayor.py --A0 0.6 --tasa_det 0.08 --meses 36   -> una corrida con parametros propios
Dependencias: numpy, matplotlib
"""
import argparse
import os
from dataclasses import dataclass, replace, fields

import numpy as np
import matplotlib

# ----------------------------------------------------------------------------
# 1. PARAMETROS (con unidad y origen)
# ----------------------------------------------------------------------------
@dataclass
class P:
    # --- exogenos / parametros ---
    registro: float = 2.0      # p/mes     personas nuevas registradas (supuesto; el CSV de la app da el ritmo real)
    tasa_det: float = 0.05     # 1/mes     fraccion de "sin riesgo" que se deteriora por mes (supuesto; la app mide la variacion DP = P(t)-P(t-1))
    p_det: float = 0.80        # adim.     prob. de que una evaluacion detecte el riesgo (sensibilidad de las reglas de alerta; supuesto)
    t_at: float = 1.0          # mes       tiempo medio entre deteccion y atencion (retardo)
    periodo: float = 1.0       # mes       periodo entre evaluaciones programadas (la app: control mensual)
    t_rec: float = 2.0         # mes       tiempo de recuperacion de evaluaciones vencidas
    K: float = 50.0            # p         backlog con el que la adherencia sube a medio camino (recordatorios/alertas por atraso)
    A0: float = 0.60           # adim.     adherencia base (escenario B=0.25, C=0.60, D=0.90)
    Amax: float = 0.95         # adim.     adherencia maxima alcanzable (0 => sin seguimiento)
    g: float = 0.20            # adim.     efecto de la confianza sobre la adherencia (bucle R1)
    tau_c: float = 3.0         # mes       retardo de formacion de la confianza
    # --- condiciones iniciales ---
    SR0: float = 80.0          # p
    RND0: float = 15.0         # p
    RD0: float = 5.0           # p
    B0: float = 0.0            # p  (evaluaciones vencidas)
    C0: float = 0.0            # adim.
    # --- simulacion ---
    dt: float = 0.25           # mes
    T: float = 24.0            # mes (horizonte)


# ----------------------------------------------------------------------------
# 2. ECUACIONES (auxiliares y flujos) - una sola funcion para simular y verificar
# ----------------------------------------------------------------------------
def auxiliares(p: P, SR, RND, RD, B, C):
    N = SR + RND + RD                                   # p
    A0e = min(p.Amax, p.A0 + p.g * C)                   # adim.  (R1: confianza sube adherencia)
    A = A0e + (p.Amax - A0e) * B / (B + p.K)            # adim.  (B1: atraso -> recordatorios -> adherencia)
    flujos = dict(
        registro=p.registro,                            # p/mes
        deterioro=SR * p.tasa_det,                      # p/mes
        deteccion=RND * A * p.p_det / p.periodo,        # p/mes
        atencion=RD / p.t_at,                           # p/mes
        vencidas=N * (1 - A) / p.periodo,               # eval/mes  evaluaciones programadas no realizadas
        recuperadas=B / p.t_rec,                        # eval/mes
    )
    C_obj = RD / (RND + RD) if (RND + RD) > 1e-12 else 0.0   # fraccion de personas en riesgo ya identificada
    return N, A, flujos, C_obj


def simular(p: P):
    n = int(round(p.T / p.dt))
    t = np.arange(n + 1) * p.dt
    out = {k: np.zeros(n + 1) for k in
           ["SR", "RND", "RD", "B", "C", "N", "A", "deterioro", "deteccion", "atencion",
            "vencidas", "recuperadas", "registro"]}
    SR, RND, RD, B, C = p.SR0, p.RND0, p.RD0, p.B0, p.C0
    for i in range(n + 1):
        N, A, f, C_obj = auxiliares(p, SR, RND, RD, B, C)
        for k, v in dict(SR=SR, RND=RND, RD=RD, B=B, C=C, N=N, A=A, **f).items():
            out[k][i] = v
        # Euler: nivel(t+dt) = nivel(t) + dt * (entradas - salidas)
        SR += p.dt * (f["registro"] - f["deterioro"])
        RND += p.dt * (f["deterioro"] - f["deteccion"])
        RD += p.dt * (f["deteccion"] - f["atencion"])
        B += p.dt * (f["vencidas"] - f["recuperadas"])
        C += p.dt * (C_obj - C) / p.tau_c
    out["t"] = t
        # indicador clave de "deteccion temprana": meses que un riesgo permanece sin detectar (Little: RND / deterioro)
    out["t_sin_det"] = out["RND"] / np.maximum(out["deterioro"], 1e-12)
    return out


# ----------------------------------------------------------------------------
# 3. EQUILIBRIO CALCULADO A MANO (algebra) para comparar con la simulacion
# ----------------------------------------------------------------------------
def equilibrio(p: P):
    """En equilibrio todas las derivadas = 0:
       SR*  = registro / tasa_det                 (deterioro = registro)
       RND* = registro*periodo / (A* p_det)       (deteccion = deterioro)
       RD*  = registro * t_at                     (atencion = deteccion)
       B*   = t_rec * N* (1-A*) / periodo         (recuperadas = vencidas)
       C*   = RD*/(RND*+RD*)
       A* se obtiene resolviendo A = A0e(C*) + (Amax-A0e) B*/(B*+K) por biseccion."""
    if p.Amax <= 0:
        return None

    def estado(A):
        SR = p.registro / p.tasa_det
        RND = p.registro * p.periodo / (A * p.p_det)
        RD = p.registro * p.t_at
        N = SR + RND + RD
        B = p.t_rec * N * (1 - A) / p.periodo
        C = RD / (RND + RD)
        return SR, RND, RD, B, C

    def f(A):
        SR, RND, RD, B, C = estado(A)
        A0e = min(p.Amax, p.A0 + p.g * C)
        return A0e + (p.Amax - A0e) * B / (B + p.K) - A

    lo, hi = 1e-6, 1.0
    if f(lo) * f(hi) > 0:
        return None
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(lo) * f(mid) <= 0:
            hi = mid
        else:
            lo = mid
    A = (lo + hi) / 2
    SR, RND, RD, B, C = estado(A)
    return dict(SR=SR, RND=RND, RD=RD, B=B, C=C, A=A)


# ----------------------------------------------------------------------------
# 4. VERIFICACIONES
# ----------------------------------------------------------------------------
def verificar(p: P, carpeta):
    import matplotlib.pyplot as plt
    print("\n=== VERIFICACION 1: EQUILIBRIO CALCULADO vs SIMULADO ===")
    pl = replace(p, T=400.0)
    o = simular(pl)
    eq = equilibrio(p)
    print(f"{'nivel':6s} {'calculado':>10s} {'simulado(t=400)':>16s} {'error %':>9s}")
    for k in ["SR", "RND", "RD", "B", "C", "A"]:
        sim = o[k][-1]
        print(f"{k:6s} {eq[k]:10.3f} {sim:16.3f} {100*abs(sim-eq[k])/max(abs(eq[k]),1e-9):9.4f}")

    print("\n=== VERIFICACION 2: CONDICIONES EXTREMAS ===")
    # 2a. Sin seguimiento: Amax=0 -> A=0 -> nadie se detecta
    o0 = simular(replace(p, A0=0.0, Amax=0.0, g=0.0, T=300))
    k = int(12 / p.dt)
    pend = (o0["RND"][-1] - o0["RND"][-1 - k]) / 12
    print(f"a) Adherencia=0: RD final={o0['RD'][-1]:.4f} (esperado 0); "
          f"RND crece {pend:.3f} p/mes en el ultimo ano (t=300) (esperado {p.registro:.3f} = registro: SR llega a su equilibrio y todo deterioro queda sin detectar)")
    # 2b. Adherencia perfecta
    o1 = simular(replace(p, A0=1.0, Amax=1.0, T=60))
    print(f"b) Adherencia=1: B final={o1['B'][-1]:.4f} (esperado 0, no hay evaluaciones vencidas)")
    # 2c. Sin deterioro
    o2 = simular(replace(p, tasa_det=0.0, T=60))
    print(f"c) tasa_det=0: RND final={o2['RND'][-1]:.4f}, RD final={o2['RD'][-1]:.4f} (esperado ->0; solo se vacian los riesgos que ya existian)")
    # 2d. Conservacion de personas: N(t) = N0 + registro*t - atencion acumulada
    o3 = simular(replace(p, T=24))
    atenc_acum = np.trapezoid(o3["atencion"], o3["t"])
    # Euler usa rectangulos izquierdos; recalcular exacto con suma de Riemann izquierda
    atenc_acum = np.sum(o3["atencion"][:-1]) * p.dt
    esperado = o3["N"][0] + p.registro * 24 - atenc_acum
    print(f"d) Conservacion: N(24)={o3['N'][-1]:.6f}  vs  N0+registro*t-atenciones={esperado:.6f}")

    print("\n=== VERIFICACION 3: PASO DE INTEGRACION (dt) ===")
    res = {}
    for dt in [1.0, 0.5, 0.25, 0.1, 0.05, 0.01]:
        r = simular(replace(p, dt=dt, T=24))
        res[dt] = r
        print(f"dt={dt:5.2f} mes -> RND(24)={r['RND'][-1]:8.4f}  RD(24)={r['RD'][-1]:7.4f}  B(24)={r['B'][-1]:7.4f}")
    ref = res[0.01]["RND"][-1]
    e = abs(res[0.25]["RND"][-1] - ref) / ref * 100
    print(f"Error relativo de dt=0.25 (adoptado) frente a dt=0.01: {e:.3f}% en RND(24)")

    fig, ax = plt.subplots(1, 2, figsize=(12, 4.2))
    for k in ["SR", "RND", "RD", "B"]:
        ax[0].plot(o["t"], o[k], label=k)
        ax[0].axhline(eq[k], ls=":", lw=0.8, c="gray")
    ax[0].set_xlim(0, 120)
    ax[0].set_title("Convergencia al equilibrio calculado (lineas punteadas)")
    ax[0].set_xlabel("mes"); ax[0].set_ylabel("personas / evaluaciones"); ax[0].legend()
    for dt in [1.0, 0.25, 0.05, 0.01]:
        ax[1].plot(res[dt]["t"], res[dt]["RND"], label=f"dt={dt}")
    ax[1].set_title("RND con distintos dt (curvas casi iguales = dt adecuado)")
    ax[1].set_xlabel("mes"); ax[1].set_ylabel("RND (personas)"); ax[1].legend()
    fig.tight_layout(); fig.savefig(os.path.join(carpeta, "03_verificacion.png"), dpi=150); plt.close(fig)


# ----------------------------------------------------------------------------
# 5. ESCENARIOS A-D
# ----------------------------------------------------------------------------
ESC = {
    "A: sin seguimiento": dict(A0=0.0, Amax=0.0, g=0.0),
    "B: adherencia baja (25%)": dict(A0=0.25),
    "C: adherencia media (60%)": dict(A0=0.60),
    "D: adherencia alta (90%)": dict(A0=0.90),
}


def escenarios(p: P, carpeta):
    import matplotlib.pyplot as plt
    print("\n=== ESCENARIOS (horizonte 24 meses) ===")
    print(f"{'escenario':28s} {'RND(24)':>8s} {'RD(24)':>7s} {'B(24)':>7s} {'A(24)':>6s} {'t_sin_det(24)':>14s}")
    runs = {}
    for nombre, kw in ESC.items():
        o = simular(replace(p, **kw))
        runs[nombre] = o
        print(f"{nombre:28s} {o['RND'][-1]:8.2f} {o['RD'][-1]:7.2f} {o['B'][-1]:7.2f} {o['A'][-1]:6.2f} {o['t_sin_det'][-1]:14.2f}")
    fig, ax = plt.subplots(2, 3, figsize=(15, 8))
    series = [("RND", "Riesgo NO detectado (personas)"), ("RD", "Riesgo detectado (personas)"),
              ("t_sin_det", "Meses que un riesgo queda sin detectar"), ("B", "Backlog de evaluaciones vencidas"),
              ("A", "Adherencia"), ("C", "Confianza (R1)")]
    for a, (k, ti) in zip(ax.flat, series):
        for nombre, o in runs.items():
            a.plot(o["t"], o[k], label=nombre)
        a.set_title(ti); a.set_xlabel("mes"); a.grid(alpha=0.3)
    ax[0, 0].legend(fontsize=8)
    fig.tight_layout(); fig.savefig(os.path.join(carpeta, "04_escenarios.png"), dpi=150); plt.close(fig)
    return runs


# ----------------------------------------------------------------------------
# 6. SENSIBILIDAD (+/-20 % de cada parametro, un parametro a la vez)
# ----------------------------------------------------------------------------
def sensibilidad(p: P, carpeta):
    import matplotlib.pyplot as plt
    print("\n=== SENSIBILIDAD: +/-20 % en cada parametro (caso base C) -> RND(24) ===")
    base = simular(p)["RND"][-1]
    print(f"Base: RND(24)={base:.3f}")
    nombres = ["tasa_det", "p_det", "t_at", "periodo", "t_rec", "K", "A0", "g", "tau_c", "registro"]
    filas = []
    for n in nombres:
        v = getattr(p, n)
        lo = simular(replace(p, **{n: v * 0.8}))["RND"][-1]
        hi = simular(replace(p, **{n: v * 1.2}))["RND"][-1]
        filas.append((n, lo - base, hi - base))
    filas.sort(key=lambda x: -max(abs(x[1]), abs(x[2])))
    print(f"{'parametro':10s} {'-20%':>9s} {'+20%':>9s}   (cambio en RND(24), personas)")
    for n, a, b in filas:
        print(f"{n:10s} {a:+9.3f} {b:+9.3f}")
    fig, ax = plt.subplots(figsize=(8, 5))
    y = np.arange(len(filas))
    ax.barh(y - 0.2, [f[1] for f in filas], 0.4, label="-20 %")
    ax.barh(y + 0.2, [f[2] for f in filas], 0.4, label="+20 %")
    ax.set_yticks(y); ax.set_yticklabels([f[0] for f in filas]); ax.invert_yaxis()
    ax.set_xlabel("cambio en RND(24) (personas)"); ax.set_title("Sensibilidad de los riesgos no detectados")
    ax.legend(); ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(os.path.join(carpeta, "05_sensibilidad.png"), dpi=150); plt.close(fig)


# ----------------------------------------------------------------------------
# 7. MODO EN VIVO (sliders)
# ----------------------------------------------------------------------------
def modo_vivo(p: P):
    import matplotlib.pyplot as plt
    from matplotlib.widgets import Slider
    fig, axs = plt.subplots(2, 2, figsize=(13, 8))
    plt.subplots_adjust(left=0.07, right=0.97, top=0.94, bottom=0.38, hspace=0.55)
    specs = [("A0", 0, 1, "A0: adherencia base (0-1)"),
             ("Amax", 0, 1, "Amax: adherencia maxima (0=sin seguimiento)"),
             ("tasa_det", 0, 0.2, "tasa_det: deterioro (1/mes)"),
             ("p_det", 0, 1, "p_det: prob. de detectar (0-1)"),
             ("t_at", 0.1, 6, "t_at: meses hasta atender"),
             ("t_rec", 0.5, 8, "t_rec: meses para recuperar backlog"),
             ("g", 0, 0.5, "g: efecto de la confianza (R1)"),
             ("registro", 0, 6, "registro: personas nuevas/mes")]
    sliders = {}
    for i, (n, lo, hi, et) in enumerate(specs):
        col, row = i % 2, i // 2
        ax = fig.add_axes([0.25 + col * 0.46, 0.27 - row * 0.055, 0.17, 0.03])
        sliders[n] = Slider(ax, et, lo, hi, valinit=getattr(p, n))
        sliders[n].label.set_fontsize(9)
    lineas = {}
    panel = [("RND", axs[0, 0]), ("RD", axs[0, 1]), ("B", axs[1, 0]), ("A", axs[1, 1])]
    o = simular(p)
    for k, a in panel:
        (lineas[k],) = a.plot(o["t"], o[k], lw=2)
        a.set_title({"RND": "RND: riesgo NO detectado (personas)", "RD": "RD: riesgo detectado (personas)",
                     "B": "B: backlog de evaluaciones vencidas", "A": "Adherencia (fraccion de evaluaciones hechas)"}[k]); a.grid(alpha=0.3)
        a.set_xlabel("mes", labelpad=2)

    def upd(_):
        q = replace(p, **{n: s.val for n, s in sliders.items()})
        o = simular(q)
        for k, a in panel:
            lineas[k].set_ydata(o[k]); a.relim(); a.autoscale_view()
        fig.canvas.draw_idle()
    for s in sliders.values():
        s.on_changed(upd)
    plt.show()


# ----------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--meses", type=float, default=None)
    for f in fields(P):
        ap.add_argument(f"--{f.name}", type=float, default=None)
    a = ap.parse_args()
    p = P()
    kw = {f.name: getattr(a, f.name) for f in fields(P) if getattr(a, f.name) is not None}
    if a.meses is not None:
        kw["T"] = a.meses
    p = replace(p, **kw)

    if a.live:
        modo_vivo(p)
        return
    matplotlib.use("Agg")
    carpeta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "salidas")
    os.makedirs(carpeta, exist_ok=True)
    if kw:
        o = simular(p)
        print("Corrida con parametros propios:", kw)
        for k in ["SR", "RND", "RD", "B", "A", "t_sin_det"]:
            print(f"{k:14s} inicial={o[k][0]:8.3f}  final={o[k][-1]:8.3f}")
        return
    verificar(p, carpeta)
    escenarios(p, carpeta)
    sensibilidad(p, carpeta)
    print(f"\nGraficas guardadas en: {carpeta}")


if __name__ == "__main__":
    main()
