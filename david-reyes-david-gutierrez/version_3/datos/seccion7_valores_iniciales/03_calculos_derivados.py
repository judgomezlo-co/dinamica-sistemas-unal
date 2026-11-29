"""Cálculos de los valores iniciales del modelo V3 (sección 7).

Cada valor se obtiene de los datos de 01_datos_fuente.csv (ids F01..F40).
Ejecutar:  python 03_calculos_derivados.py
Genera:    02_valores_modelo.csv y 03_calculos_salida.txt
"""
import csv
import math

out = []          # filas de 02_valores_modelo.csv
log = []          # texto de 03_calculos_salida.txt


def reg(param, v2, v3, tipo, calculo, fuentes, rango=""):
    out.append(dict(parametro=param, valor_v2=v2, valor_v3=v3, tipo=tipo,
                    calculo=calculo, ids_fuente=fuentes, rango_sensibilidad=rango))
    log.append(f"{param:<10} V2={v2!s:<10} V3={v3!s:<10} [{tipo}]  {calculo}")


# --- Datos fuente (ids de 01_datos_fuente.csv) ---------------------------
N = 6                                  # F01: equipo <= 10 incl. PO y SM
merge_obs = 1.54                       # F02/F03: franja buena 1,2-2 PR/persona/semana
perdida_besker = 0.23                  # F08
stripe_deuda, stripe_malo, stripe_sem = 13.5, 3.8, 41.1   # F09, F10
tdr_b_max = 0.10                       # F11: calificación B hasta 10 %
f_mckinsey = (0.10, 0.20)              # F15
a_sonar_2025, a_sonar_2026 = 0.42, 0.65  # F17, F18
verifica_siempre = 0.48                # F20
adop_dora = 0.90                       # F21
cui, cui_se = 0.2608, 0.103            # F05, F06
metr_lento = 0.19                      # F07
swe_m0, swe_m48 = 0.4372, 0.615        # F29, F30
codera_ia, codera_h = 10.83, 6.45      # F33
boehm, perspectivas = 0.60, 0.35       # F35, F36
cfr_medio = 0.10                       # F26
anthropic_gap = 0.67 - 0.50            # F27

# --- Derivaciones --------------------------------------------------------
E_D0 = 1 - perdida_besker
p0 = merge_obs / E_D0
reg("N", 6, N, "DD", "Scrum Guide: equipo de 10 o menos con PO y SM -> 6 desarrolladores", "F01")
reg("p0", 2, round(p0, 2), "DV", f"p_obs / E_D(0,1) = {merge_obs} / {E_D0:.2f} = {p0:.2f}",
    "F02 F03 F08", f"{1.2/E_D0:.1f} a {2/E_D0:.1f}")

f = f_mckinsey[0]
reg("f", 0.05, f, "DV", "Piso de McKinsey (10-20 %); GitClear 2024 <10 % de código movido; E3 usa 0,20",
    "F15 F16", "0,04 a 0,25")

B0 = N * p0 * (1 - f) * E_D0 * 26
reg("B0", 300, round(B0), "EQ", f"N p0 (1-f) E_D(0,1) x 26 = 6x{p0:.2f}x{1-f:.2f}x{E_D0:.2f}x26 = {B0:.1f}",
    "F02 F08 F15")
B0 = round(B0)

D0 = tdr_b_max * B0
reg("D0", 20, round(D0), "DV", f"razón de deuda 10 % (límite calificación B) x B0 = {D0:.1f}", "F11",
    f"{0.05*B0:.0f} a {0.20*B0:.0f}")
D0 = round(D0)

ED = [(0, 1.0), (0.10, round(E_D0, 2)), (0.20, round(1 - stripe_deuda / stripe_sem, 2)),
      (0.50, round(1 - (stripe_deuda + stripe_malo) / stripe_sem, 2)), (1.0, 0.50)]
reg("E_D", "1 -> 0,5", "; ".join(f"{x}->{y}" for x, y in ED), "DV",
    f"Besker 23 %; Stripe {stripe_deuda}/{stripe_sem}={stripe_deuda/stripe_sem:.2f} y "
    f"{stripe_deuda+stripe_malo}/{stripe_sem}={(stripe_deuda+stripe_malo)/stripe_sem:.2f}; piso 0,5 de la V2",
    "F08 F09 F10 F11", "tabla o elasticidad -0,72 (F12)")

a_max = adop_dora
K0 = a_sonar_2025 / a_max
reg("a_max", 0.9, a_max, "DD", "Adopción DORA 2025", "F21", "0,8 a 1,0")
reg("a(0)", 0.27, a_sonar_2025, "DD", "Sonar 2026: 42 % del código confirmado", "F17")
reg("K(0)", 0.3, round(K0, 2), "DV", f"a(0)/a_max = {a_sonar_2025}/{a_max} = {K0:.3f}; "
    f"entre 33 % (SO 2025) y 70 % (DORA 2025); 1-{verifica_siempre} = {1-verifica_siempre:.2f} no siempre verifica",
    "F17 F20 F21 F22 F23", "0,33 a 0,55")
K0 = round(K0, 2)

M_inf = 0.9
M0, M48 = round(swe_m0, 2), round(swe_m48, 2)
c0 = math.log(M_inf / M0 - 1)
c48 = math.log(M_inf / M48 - 1)
k = (c0 - c48) / 48
M104 = M_inf / (1 + math.exp(c0 - k * 104))
reg("M(t)", "0,5 -> 0,9", f"{M0} -> {M48} -> {M104:.2f}", "DD/DV",
    f"logística M_inf=0,9; c0={c0:.4f}; k={k:.5f}/semana", "F29 F30 F31")

g = cui / (a_sonar_2025 * M0)
reg("g", 0.8, round(g, 1), "DV", f"0,2608 / (0,42 x 0,44) = {g:.3f}; con a=0,9 y M={M104:.2f}: "
    f"multiplicador {1 + round(g,1)*0.9*M104:.2f} (F04: casi el doble)", "F05 F04",
    f"{-metr_lento/(1+metr_lento)/(a_sonar_2025*M0):.2f} a {(cui+1.96*cui_se)/(a_sonar_2025*M0):.2f}")
g = round(g, 1)

U0, kappa, r0 = 0.90, 0.30, boehm
r_ini = r0 * U0 * (1 - kappa * K0)
reg("r0", "-", r0, "DD", "Revisiones de pares detectan 60 % de los defectos", "F35",
    f"0,45 a {boehm*(1+perspectivas):.2f}")
reg("kappa", "a calibrar", kappa, "SP", f"r(0) = 0,6 x 0,9 x (1-0,3x{K0}) = {r_ini:.3f}; "
    f"rango Boehm x cobertura Sonar = {boehm*verifica_siempre:.2f} a {boehm:.2f}", "F20 F35 F40", "0,15 a 0,6")
reg("U(0)", 0.8, U0, "DV/SP", "cota inferior 0,67 (Anthropic, biblioteca nueva); código mayormente sin IA (6 % en 2023)",
    "F19 F27", "0,67 a 1,0")

delta_h = (f / (1 - f)) / (1 - r_ini)
reg("delta_h", 0.05, round(delta_h, 2), "EQ", f"f/(1-f)/(1-r(0)) = {f/(1-f):.4f}/{1-r_ini:.3f} = {delta_h:.3f}", "F15 F35")
delta_h = round(delta_h, 2)
ratio = codera_ia / codera_h
delta_ia = round(ratio, 1) * delta_h / (1 - M0)
reg("delta_IA", 0.35, round(delta_ia, 2), "DV", f"razón {codera_ia}/{codera_h} = {ratio:.2f} ~ 1,7 (cifra publicada); "
    f"1,7 x {delta_h} / (1-{M0}) = {delta_ia:.3f}", "F33 F34 F13", "razón 1,3 a 1,75")

eta = cfr_medio / (D0 * (1 - r_ini))
reg("eta", "a calibrar", round(eta, 4), "DV", f"I(0)=0,10 / (22 x {1-r_ini:.3f}) = {eta:.5f}", "F26")

reg("tau_K", 8, 8, "DV", "Ganancia de velocidad se disipa en ~2 meses", "F14", "4 a 26 semanas")
reg("lambda", 0.05, 0.05, "DV", "1/lambda = 20 semanas (~4,6 meses) de incorporación", "F37 F38", "0,03 a 0,12")


def caida(mu, U=0.9, a=0.9, r=0.4, lam=0.05, semanas=26, dt=0.25):
    U_ini = U
    for _ in range(int(semanas / dt)):
        U += dt * (lam * (1 - a) * (1 - U) - mu * a * (1 - r) * U)
    return U_ini - U


lo, hi = 0.0, 0.2
for _ in range(60):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if caida(mid) < anthropic_gap else (lo, mid)
reg("mu", 0.04, round(mid, 3), "CB", f"caída de U en 26 sem. con a=0,9 y r=0,4 = {anthropic_gap:.2f} -> mu={mid:.4f}; "
    f"con mu=0,04 la caída sería {caida(0.04):.2f}", "F27", "0,009 a 0,034")
reg("alpha", "a calibrar", 0.5, "SP", "ganancia 26 % -> K* sube 0,13", "F07")
reg("beta", "a calibrar", 0.7, "CB", "a(48) = 0,65 en E1 (ver 04_simulacion/calibracion_beta.csv)", "F17 F18", "0,5 a 0,8")
reg("gamma", "a calibrar", 1.0, "SP", "CFR 10 % -> 20 % baja K* 0,10 (orden de la caída 43 % -> 33 % de SO)", "F23 F26")
reg("E_P", "1 -> 0,4", "P<=1:1; 1,5:0,7; >=2:0,4", "SP", "Kuutila et al.: la mayoría de 88 estudios reporta menos calidad con presión", "F39")
reg("r_min E2", 0.7, 0.7, "DV", f"entre {boehm} y {boehm*(1+perspectivas):.2f} (revisión por perspectivas)", "F35 F36")
reg("vel. M E4", "0,9 en 52 sem.", "x2", "DV", "duplicación del horizonte 196 -> 89-131 días", "F32")

with open("02_valores_modelo.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0]))
    w.writeheader()
    w.writerows(out)

texto = "Cálculos de los valores iniciales V3\n" + "=" * 40 + "\n" + "\n".join(log) + "\n"
open("03_calculos_salida.txt", "w", encoding="utf-8").write(texto)
print(texto)
