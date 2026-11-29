"""Exporta las series de la comprobación preliminar (sección 7.5) y las calibraciones.

Ejecutar desde esta carpeta:  python exportar_series.py
Genera: series_escenarios.csv, resumen_escenarios.csv, calibracion_beta.csv,
        calibracion_mu.csv, sensibilidad_forma_ED.csv
"""
import csv
import modelo_v3 as m

CAMPOS = ["t", "B", "C", "D", "K", "U", "M", "a", "r", "Des", "Gen", "Pago", "P", "I", "ED"]
INICIOS = [0, 26, 52, 78, 104]


def guardar(nombre, filas, campos):
    with open(nombre, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=campos)
        w.writeheader()
        for f in filas:
            w.writerow({k: (round(v, 4) if isinstance(v, float) else v) for k, v in f.items() if k in campos})


def duraciones(rows):
    out = []
    for k in range(4):
        w = [r for r in rows if INICIOS[k] < r["t"] <= INICIOS[k + 1] and r["B"] <= 1e-6]
        out.append(round(w[0]["t"] - INICIOS[k], 2) if w else ">26")
    return out


series, resumen = [], []
for nombre, cfg in m.SCEN.items():
    rows, _ = m.run(**cfg)
    for r in rows:
        series.append(dict(escenario=nombre, **r))
    d = duraciones(rows)
    fin = rows[-1]
    resumen.append(dict(escenario=nombre, dur_p1=d[0], dur_p2=d[1], dur_p3=d[2], dur_p4=d[3],
                        deuda_pico=round(max(r["D"] for r in rows), 1), deuda_104=round(fin["D"], 1),
                        K_104=round(fin["K"], 3), U_104=round(fin["U"], 3), a_48=round(m.at(rows, 48)["a"], 3)))
guardar("series_escenarios.csv", series, ["escenario"] + CAMPOS)
guardar("resumen_escenarios.csv", resumen, list(resumen[0]))

# Calibración de beta contra Sonar (a = 0,42 en semana 0 y 0,65 en semana 48)
cal = []
for beta in (0.4, 0.5, 0.6, 0.7, 0.8):
    rows, _ = m.run(beta=beta)
    for r in rows:
        cal.append(dict(beta=beta, t=r["t"], a=r["a"], K=r["K"]))
guardar("calibracion_beta.csv", cal, ["beta", "t", "a", "K"])

# Calibración de mu: a = 0,9 y r = 0,4 constantes durante 26 semanas
cal = []
for mu in (0.017, 0.04):
    U = 0.9
    for i in range(105):
        cal.append(dict(mu=mu, t=i * 0.25, U=U))
        U += 0.25 * (0.05 * 0.1 * (1 - U) - mu * 0.9 * 0.6 * U)
guardar("calibracion_mu.csv", cal, ["mu", "t", "U"])

# Sensibilidad de H1 a la forma de E_D
def ed_pow(x, x0=0.10, e=0.72):
    return 1.0 if x <= 0 else (1 - 0.23 * x / x0 if x < x0 else 0.77 * (x / x0) ** (-e))

sens = []
tabla = m.ED
for etiqueta, fn in (("tabla", tabla), ("elasticidad_-0.72", ed_pow)):
    m.ED = fn
    r0, _ = m.run(**m.SCEN["E0"])
    r1, _ = m.run()
    for a, b in zip(r0, r1):
        sens.append(dict(forma_ED=etiqueta, t=a["t"], C_E0=a["C"], C_E1=b["C"], D_E1=b["D"], ED_E1=b["ED"]))
m.ED = tabla
guardar("sensibilidad_forma_ED.csv", sens, ["forma_ED", "t", "C_E0", "C_E1", "D_E1", "ED_E1"])
print("listo")
