"""Figuras de evidencia de la sección 7 (valores iniciales del modelo V3).

Ejecutar desde la carpeta seccion7_valores_iniciales:  python 05_figuras.py
Requiere haber corrido antes 04_simulacion/exportar_series.py.
Genera los PNG de la carpeta figuras/.
"""
import datetime as dt
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# Paleta de referencia (modo claro), en orden fijo
S = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": "#bbbbbb", "axes.labelcolor": TXT2,
    "xtick.color": TXT2, "ytick.color": TXT2, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.8, "axes.spines.top": False, "axes.spines.right": False,
    "axes.titlesize": 11, "axes.titleweight": "bold", "axes.titlecolor": TXT,
    "legend.frameon": False, "axes.axisbelow": True, "figure.dpi": 150, "lines.linewidth": 2,
})
OUT = "figuras"
os.makedirs(OUT, exist_ok=True)
T0 = dt.date(2025, 10, 1)


def fecha(sem):
    return [T0 + dt.timedelta(weeks=float(w)) for w in np.atleast_1d(sem)]


def nota(fig, texto):
    fig.text(0.01, 0.005, texto, fontsize=7.5, color=TXT2, ha="left", va="bottom", wrap=True)


def guardar(fig, nombre):
    fig.savefig(os.path.join(OUT, nombre), bbox_inches="tight")
    plt.close(fig)


ser = pd.read_csv("04_simulacion/series_escenarios.csv")
e1 = ser[ser.escenario == "E1"]

# ---------------------------------------------------------------- fig01
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2))
pts = [(dt.date(2023, 6, 1), 6, "Sonar: 6 % (2023)"), (dt.date(2025, 10, 1), 42, "Sonar 2026: 42 %"),
       (dt.date(2026, 9, 1), 65, "Sonar 2027: 65 %")]
ax1.plot(fecha(e1.t), e1.a * 100, color=S[0], label="Modelo E1: a(t) = 0,9·K")
ax1.scatter([p[0] for p in pts], [p[1] for p in pts], s=60, color=S[1], zorder=3,
            edgecolor="white", linewidth=2, label="Dato observado (Sonar)")
for d, v, lab in pts:
    ax1.annotate(lab, (d, v), xytext=(6, -14 if v > 50 else 6), textcoords="offset points", fontsize=8, color=TXT)
ax1.axhline(90, color=TXT2, lw=1, ls="--")
ax1.text(dt.date(2023, 7, 1), 92, "a_max = 0,9 (DORA 2025: 90 % de adopción)", fontsize=8, color=TXT2)
ax1.set_title("Código confirmado hecho con IA")
ax1.set_ylabel("% del código")
ax1.set_ylim(0, 100)
import matplotlib.dates as mdates
ax1.xaxis.set_major_locator(mdates.YearLocator())
ax1.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
ax1.tick_params(axis="x", labelsize=8)
ax1.text(dt.date(2023, 7, 1), 72, "Las caídas del modelo son semanas\nsin backlog entre proyectos", fontsize=7.5, color=TXT2)
ax1.legend(loc="lower right", fontsize=8)

encuestas = [("SO 2024: confía en la precisión", 43), ("SO 2025: confía en la precisión", 33),
             ("DORA 2025: confía mucho o muchísimo", 24), ("DORA 2025: confía al menos algo", 70),
             ("Sonar 2026: no siempre verifica", 52)]
y = np.arange(len(encuestas))
ax2.barh(y, [e[1] for e in encuestas], color=S[0], height=0.55)
for i, (lab, v) in enumerate(encuestas):
    ax2.text(v + 1, i, f"{v} %", va="center", fontsize=8, color=TXT)
ax2.set_yticks(y, [e[0] for e in encuestas], fontsize=8)
ax2.axvline(47, color=S[1], lw=2)
ax2.text(48.5, -0.62, "K(0) = 0,47 = 0,42 / 0,9", color=TXT, fontsize=8)
ax2.set_xlim(0, 100)
ax2.set_ylim(len(encuestas) - 0.5, -0.9)
ax2.grid(axis="y", visible=False)
ax2.set_xlabel("% de encuestados")
ax2.set_title("Confianza declarada frente a K(0)")
nota(fig, "Fuentes: Sonar State of Code 2026 y 2027; Stack Overflow Developer Survey 2025; DORA 2025. "
          "Semana 0 del modelo = octubre de 2025. Ids F17-F23 en 01_datos_fuente.csv.")
fig.tight_layout(rect=(0, 0.05, 1, 1))
guardar(fig, "fig01_adopcion_y_confianza.png")

# ---------------------------------------------------------------- fig02
c0, k, Minf = 0.0445, 0.01642, 0.9
w = np.arange(0, 104.25, 0.25)
fig, ax = plt.subplots(figsize=(9, 4.5))
ax.plot(fecha(w), 100 * Minf / (1 + np.exp(c0 - k * w)), color=S[0], label="M(t) base (E1)")
ax.plot(fecha(w), 100 * Minf / (1 + np.exp(c0 - 2 * k * w)), color=S[1], ls="--", label="M(t) acelerada (E4)")
obs = [(dt.date(2025, 9, 19), 23.3, "GPT-5, artículo (23,3 %)"),
       (dt.date(2025, 10, 15), 43.72, "SWE-Agent + Claude Sonnet 4.5 (43,7 %)"),
       (dt.date(2026, 9, 14), 61.5, "Tablero estandarizado Scale (61,5 %)")]
ax.scatter([o[0] for o in obs], [o[1] for o in obs], s=60, color=S[2], edgecolor="white", linewidth=2,
           zorder=3, label="SWE-bench Pro público")
ax.scatter([dt.date(2026, 7, 29)], [80.3], s=60, facecolor="white", edgecolor=S[2], linewidth=2, zorder=3,
           label="Reportado por fabricantes (no estandarizado)")
for d, v, lab in obs + [(dt.date(2026, 7, 29), 80.3, "BenchLM (80,3 %)")]:
    ax.annotate(lab, (d, v), xytext=(6, -12), textcoords="offset points", fontsize=8, color=TXT)
ax.axhline(90, color=TXT2, lw=1, ls=":")
ax.text(dt.date(2025, 9, 1), 91.5, "Asíntota M∞ = 0,9", fontsize=8, color=TXT2)
ax.set_ylim(0, 100)
ax.set_ylabel("% de tareas resueltas")
ax.set_title("Capacidad del modelo M: anclas de SWE-bench Pro")
ax.legend(loc="lower right", fontsize=8)
nota(fig, "La curva base pasa por M(0) = 0,44 y M(48) = 0,61. E4 avanza al doble de velocidad (METR TH1.1: "
          "duplicación de 196 a 89-131 días). Ids F28-F32.")
fig.tight_layout(rect=(0, 0.05, 1, 1))
guardar(fig, "fig02_capacidad_modelo_M.png")

# ---------------------------------------------------------------- fig03
fig, ax = plt.subplots(figsize=(9, 4.5))
X = [0, 0.10, 0.20, 0.50, 1.0]
Y = [1.0, 0.77, 0.67, 0.58, 0.50]
xs = np.linspace(0, 1, 400)
ax.plot(xs, np.interp(xs, X, Y), color=S[0], label="Tabla E_D (V3)")
pw = [1 - 0.23 * x / 0.1 if x < 0.1 else 0.77 * (x / 0.1) ** -0.72 for x in xs]
ax.plot(xs, pw, color=S[1], ls="--", label="Elasticidad −0,72 (He et al.), sensibilidad")
ax.plot([0, 0.5], [1, 0.5], color=TXT2, lw=1, ls=":", label="V2: lineal 1 → 0,5")
anclas = [(0.10, 0.77, "Besker: 23 % del tiempo perdido"), (0.20, 0.67, "Stripe: 13,5 de 41,1 h"),
          (0.50, 0.58, "Stripe: 17,3 de 41,1 h"), (1.0, 0.50, "Piso de la V2")]
ax.scatter([a[0] for a in anclas], [a[1] for a in anclas], s=60, color=S[0], edgecolor="white", linewidth=2, zorder=3)
for x, yv, lab in anclas:
    ax.annotate(lab, (x, yv), xytext=(6, 6), textcoords="offset points", fontsize=8, color=TXT)
for lo, hi, lab in [(0, 0.05, "A"), (0.05, 0.10, "B"), (0.10, 0.20, "C"), (0.20, 0.50, "D"), (0.50, 1.0, "E")]:
    ax.axvspan(lo, hi, color="#f3f3f3" if lab in "ACE" else "white", zorder=0)
    ax.text((lo + hi) / 2, 0.02, lab, ha="center", fontsize=9, color=TXT2)
ax.set_xlim(0, 1)
ax.set_ylim(0, 1.05)
ax.set_xlabel("Deuda relativa D / B0 (franjas: calificación de SonarQube)")
ax.set_ylabel("Multiplicador de productividad E_D")
ax.set_title("Efecto de la deuda en la productividad")
ax.legend(loc="upper right", fontsize=8)
nota(fig, "D(0) = 22 → D/B0 = 0,10 (límite de la calificación B). Ids F08-F12.")
fig.tight_layout(rect=(0, 0.05, 1, 1))
guardar(fig, "fig03_efecto_deuda_ED.png")

# ---------------------------------------------------------------- fig04
fig, ax = plt.subplots(figsize=(9, 3.2))
bandas = [("LinearB 2026", [(0, 0.66, "Por mejorar"), (0.66, 1.2, "Regular"), (1.2, 2.0, "Buena"), (2.0, 3.0, "Élite")]),
          ("LinearB (ayuda)", [(0, 1.0, "Por mejorar"), (1.0, 1.5, "Regular"), (1.5, 2.0, "Buena"), (2.0, 3.0, "Élite")])]
tonos = ["#f3f3f3", "#dcdcdc", "#bcd6f5", "#8fbbee"]
for i, (nom, bs) in enumerate(bandas):
    for j, (a, b, lab) in enumerate(bs):
        ax.barh(i, b - a, left=a, color=tonos[j], height=0.6, edgecolor="white", linewidth=2)
        ax.text((a + b) / 2, i, lab, ha="center", va="center", fontsize=8, color=TXT)
ax.axvline(1.54, color=S[1], lw=2)
ax.text(1.52, -0.52, "Observado con deuda: 1,54", color=TXT, fontsize=8, ha="right")
ax.axvline(2.0, color=S[0], lw=2)
ax.text(2.04, -0.52, "p0 = 1,54 / 0,77 = 2,0", color=TXT, fontsize=8)
ax.set_ylim(-0.7, 1.4)
ax.set_yticks([0, 1], [b[0] for b in bandas])
ax.set_xlim(0, 3)
ax.set_xlabel("PR fusionados por desarrollador y semana")
ax.set_title("Productividad base p0")
ax.grid(axis="y", visible=False)
nota(fig, "LinearB: 8,1 millones de PRs de 4.813 equipos (2026). 0,77 = 1 − 23 % de Besker et al. Ids F02, F03, F08.")
fig.tight_layout(rect=(0, 0.07, 1, 1))
guardar(fig, "fig04_productividad_p0.png")

# ---------------------------------------------------------------- fig05
fig, ax = plt.subplots(figsize=(9, 4.2))
mult = [("CodeRabbit: lógica y corrección", 1.75), ("CodeRabbit: total por PR (10,83 / 6,45)", 1.68),
        ("CodeRabbit: mantenibilidad", 1.64), ("CodeRabbit: seguridad", 1.57),
        ("CodeRabbit: rendimiento", 1.42), ("He et al.: complejidad", 1.41),
        ("CodeRabbit: problemas críticos", 1.40), ("He et al.: advertencias estáticas", 1.30)]
y = np.arange(len(mult))
ax.barh(y, [m[1] for m in mult], color=S[0], height=0.55)
for i, (_, v) in enumerate(mult):
    ax.text(v + 0.03, i, f"{v:.2f}×".replace(".", ","), va="center", fontsize=8, color=TXT)
ax.set_yticks(y, [m[0] for m in mult], fontsize=8)
ax.axvline(1.0, color=TXT2, lw=1)
ax.axvline(1.7, color=S[1], lw=2)
ax.text(1.72, 7.35, "V3: 1,7×", color=TXT, fontsize=8)
ax.text(2.05, 5.5, "V2 suponía 7×\n(0,35 / 0,05)", color=TXT2, fontsize=8)
ax.set_xlim(0, 2.6)
ax.set_xlabel("Veces más problemas en código con IA que en código humano")
ax.set_title("Deuda por tarea con IA frente a manual (δ_IA / δ_h)")
ax.invert_yaxis()
nota(fig, "CodeRabbit: 470 PRs de código abierto (320 con IA, 150 humanos), dic. 2025. He et al.: MSR 2026. Ids F13, F33, F34.")
fig.tight_layout(rect=(0, 0.05, 1, 1))
guardar(fig, "fig05_calidad_IA_vs_humano.png")

# ---------------------------------------------------------------- fig06
fig, ax = plt.subplots(figsize=(9, 3.4))
filas = [("Boehm y Basili × cobertura Sonar (48-100 %)", 0.29, 0.60),
         ("Revisión de pares (Boehm y Basili)", 0.60, 0.60),
         ("Revisión por perspectivas (+35 %)", 0.81, 0.81)]
for i, (lab, a, b) in enumerate(filas):
    if a == b:
        ax.scatter([a], [i], s=60, color=S[0], edgecolor="white", linewidth=2, zorder=3)
        ax.text(a + 0.01, i + 0.18, f"{a:.2f}".replace(".", ","), fontsize=8, color=TXT)
    else:
        ax.plot([a, b], [i, i], color=S[0], lw=6, solid_capstyle="round")
        ax.text(a, i + 0.25, f"{a:.2f} a {b:.2f}".replace(".", ","), fontsize=8, color=TXT)
ax.axvline(0.464, color=S[1], lw=2)
ax.text(0.455, 2.55, "r(0) = 0,6·0,9·(1−0,3·0,47) = 0,46", fontsize=8, color=TXT, ha="right")
ax.axvline(0.70, color=S[2], lw=2, ls="--")
ax.text(0.71, -0.6, "Piso de E2 = 0,70", fontsize=8, color=TXT)
ax.set_yticks(range(len(filas)), [f[0] for f in filas], fontsize=8)
ax.set_xlim(0, 1)
ax.set_ylim(-0.8, 2.9)
ax.set_xlabel("Fracción de la deuda que detecta la revisión")
ax.set_title("Rigor de revisión r")
nota(fig, "Ids F20, F35, F36.")
fig.tight_layout(rect=(0, 0.05, 1, 1))
guardar(fig, "fig06_rigor_revision.png")

# ---------------------------------------------------------------- fig07
mu = pd.read_csv("04_simulacion/calibracion_mu.csv")
fig, ax = plt.subplots(figsize=(8, 4))
for i, (val, lab) in enumerate([(0.017, "μ = 0,017 (V3, calibrado)"), (0.04, "μ = 0,04 (V2)")]):
    d = mu[mu.mu == val]
    ax.plot(d.t, d.U, color=S[i], label=lab)
    ax.text(26.3, d.U.iloc[-1], f"{d.U.iloc[-1]:.2f}", va="center", fontsize=8, color=TXT)
ax.axhline(0.73, color=TXT2, lw=1, ls="--")
ax.text(0.5, 0.745, "Meta: 0,90 − 0,17 = 0,73 (brecha de Anthropic: 50 % frente a 67 %)", fontsize=8, color=TXT2)
ax.set_xlim(0, 29)
ax.set_ylim(0.4, 1.0)
ax.set_xlabel("Semanas de uso intensivo (a = 0,9; r = 0,4)")
ax.set_ylabel("Comprensión U")
ax.set_title("Calibración de la erosión de comprensión μ")
ax.legend(loc="lower left", fontsize=8)
nota(fig, "Id F27. Datos en 04_simulacion/calibracion_mu.csv.")
fig.tight_layout(rect=(0, 0.05, 1, 1))
guardar(fig, "fig07_calibracion_mu.png")

# ---------------------------------------------------------------- fig08
cb = pd.read_csv("04_simulacion/calibracion_beta.csv")
fig, ax = plt.subplots(figsize=(9, 4.3))
for i, b in enumerate(sorted(cb.beta.unique())):
    d = cb[(cb.beta == b) & (cb.t <= 60)]
    ax.plot(d.t, d.a, color=S[i], lw=2.6 if b == 0.7 else 1.4, label=f"β = {str(b).replace('.', ',')}" + (" (V3)" if b == 0.7 else ""))
ax.scatter([0, 48], [0.42, 0.65], s=70, color=TXT, zorder=4, edgecolor="white", linewidth=2, label="Sonar (oct. 2025, sep. 2026)")
ax.annotate("0,42", (0, 0.42), xytext=(6, -12), textcoords="offset points", fontsize=8)
ax.annotate("0,65", (48, 0.65), xytext=(6, 6), textcoords="offset points", fontsize=8)
ax.axvspan(19.5, 26, color="#f3f3f3", zorder=0)
ax.text(19.8, 0.33, "Proyecto 1 terminado:\nV cae y arrastra K", fontsize=7.5, color=TXT2)
ax.set_xlim(0, 60)
ax.set_ylim(0.3, 0.85)
ax.set_xlabel("Semana (0 = octubre de 2025)")
ax.set_ylabel("Fracción de trabajo con IA a")
ax.set_title("Calibración de β contra la adopción observada")
ax.legend(loc="lower right", fontsize=8, ncol=2)
nota(fig, "Ids F17, F18. Datos en 04_simulacion/calibracion_beta.csv.")
fig.tight_layout(rect=(0, 0.05, 1, 1))
guardar(fig, "fig08_calibracion_beta.png")

# ---------------------------------------------------------------- fig09
fig, axs = plt.subplots(1, 2, figsize=(12, 4.4))
for i, esc in enumerate(["E0", "E1", "E2", "E3", "E4", "E5", "E6"]):
    d = ser[ser.escenario == esc]
    axs[0].plot(d.t, d.D, color=S[i], lw=1.8, label=esc)
    axs[1].plot(d.t, d.a, color=S[i], lw=1.8, label=esc)
for t in (26, 52, 78):
    for ax in axs:
        ax.axvline(t, color=TXT2, lw=0.8, ls=":")
axs[0].set_title("Deuda técnica D")
axs[0].set_ylabel("tareas de retrabajo")
axs[1].set_title("Fracción de trabajo con IA a")
for ax in axs:
    ax.set_xlabel("Semana")
    ax.set_xlim(0, 115)
h, l = axs[0].get_legend_handles_labels()
fig.legend(h, l, loc="upper center", ncol=7, fontsize=8, bbox_to_anchor=(0.5, 1.04))
for esc, yv in (("E1", 60), ("E5", 56), ("E4", 40), ("E0", 12), ("E2, E3, E6", 2)):
    axs[0].text(104.8, yv, esc, fontsize=7.5, color=TXT, va="center")
nota(fig, "Comprobación preliminar (sección 7.5), tabla E_D base. Líneas punteadas: llegada de proyectos. "
          "Datos en 04_simulacion/series_escenarios.csv.")
fig.tight_layout(rect=(0, 0.05, 1, 1))
guardar(fig, "fig09_escenarios_deuda_y_adopcion.png")

# ---------------------------------------------------------------- fig10
se = pd.read_csv("04_simulacion/sensibilidad_forma_ED.csv")
fig, axs = plt.subplots(1, 2, figsize=(12, 4.2), sharey=True)
for ax, forma, tit in zip(axs, ["tabla", "elasticidad_-0.72"], ["E_D tabla (base)", "E_D elasticidad −0,72 (He et al.)"]):
    d = se[se.forma_ED == forma]
    ax.plot(d.t, d.C_E0, color=S[0], label="E0 sin IA")
    ax.plot(d.t, d.C_E1, color=S[1], label="E1 adopción libre")
    ax.set_title(tit)
    ax.set_xlabel("Semana")
    if forma == "tabla":
        ax.text(105, d.C_E0.iloc[-1], "864 (ambos)", fontsize=8, va="center")
    else:
        ax.text(105, d.C_E0.iloc[-1], f"{d.C_E0.iloc[-1]:.0f}", fontsize=8, va="center")
        ax.text(105, d.C_E1.iloc[-1], f"{d.C_E1.iloc[-1]:.0f}", fontsize=8, va="center")
    ax.set_xlim(0, 120)
axs[0].set_ylabel("Tareas entregadas acumuladas C")
axs[0].legend(loc="upper left", fontsize=8)
axs[1].axvline(30, color=TXT2, lw=1, ls="--")
axs[1].text(31, 60, "Cruce: semana 30", fontsize=8, color=TXT2)
nota(fig, "Con la tabla, E1 nunca cae por debajo de E0; con la elasticidad aparece el patrón de H1. "
          "Datos en 04_simulacion/sensibilidad_forma_ED.csv.")
fig.tight_layout(rect=(0, 0.05, 1, 1))
guardar(fig, "fig10_H1_segun_forma_ED.png")
print("figuras listas:", sorted(os.listdir(OUT)))
