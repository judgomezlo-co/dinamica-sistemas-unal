# Evidencia de la sección 7: valores iniciales del modelo V3

Esta carpeta guarda los datos, cálculos y figuras que respaldan la sección 7 de `proyecto_dinamica_sistemas_V3.tex`.
Los datos se buscaron el 28 de noviembre de 2026. Las filas consultadas el 17 de noviembre de 2026 vienen de la búsqueda anterior del proyecto (`fuentes-y-parametros-modelo-deuda-tecnica-ia.md`).

## Contenido

| Archivo | Qué contiene |
|---|---|
| `01_datos_fuente.csv` | 40 datos publicados (F01 a F40), con valor, unidad, fuente, tipo de fuente, fecha, URL, fecha de consulta y el parámetro que alimentan. |
| `02_valores_modelo.csv` | Cada parámetro del modelo con su valor en V2 y V3, tipo de respaldo, cálculo, ids de las fuentes y rango de sensibilidad. Lo genera `03_calculos_derivados.py`. |
| `03_calculos_derivados.py` | Recalcula todos los valores derivados a partir de los datos fuente. |
| `03_calculos_salida.txt` | Salida del script anterior: el paso a paso de cada cálculo. |
| `evidencia_seccion7.xlsx` | Las tablas anteriores y el resumen de escenarios en un solo libro, con enlaces a las fuentes. |
| `04_simulacion/modelo_v3.py` | Ecuaciones del modelo en Python (Euler, Δt = 0,25), usadas en la comprobación de la sección 7.5. |
| `04_simulacion/exportar_series.py` | Corre los escenarios y las calibraciones, y exporta los CSV de esta carpeta. |
| `04_simulacion/series_escenarios.csv` | Series semanales de E0 a E6 (B, C, D, K, U, M, a, r, flujos, P, I, E_D). |
| `04_simulacion/resumen_escenarios.csv` | Duración de cada proyecto, deuda pico y final, K y U al final, a en la semana 48. |
| `04_simulacion/calibracion_beta.csv` | a(t) para β entre 0,4 y 0,8, comparada con Sonar (0,42 y 0,65). |
| `04_simulacion/calibracion_mu.csv` | U(t) con μ = 0,017 (V3) y μ = 0,04 (V2) en uso intensivo. |
| `04_simulacion/sensibilidad_forma_ED.csv` | Entrega acumulada de E0 y E1 con la tabla E_D y con la elasticidad −0,72. |
| `05_figuras.py` | Genera las figuras. |
| `figuras/` | 10 figuras de evidencia (ver abajo). |

## Figuras

| Figura | Respalda |
|---|---|
| `fig01_adopcion_y_confianza.png` | a(0) = 0,42, a_max = 0,9 y K(0) = 0,47 frente a la confianza declarada |
| `fig02_capacidad_modelo_M.png` | Curva de M anclada en SWE-bench Pro y la curva acelerada de E4 |
| `fig03_efecto_deuda_ED.png` | Tabla E_D con anclas de Besker y Stripe, franjas de SonarQube y alternativa de He et al. |
| `fig04_productividad_p0.png` | p0 = 2 a partir de los benchmarks de LinearB |
| `fig05_calidad_IA_vs_humano.png` | Razón δ_IA / δ_h = 1,7 (CodeRabbit, He et al.) frente al 7 de la V2 |
| `fig06_rigor_revision.png` | r0 = 0,6, r(0) = 0,46 y piso de E2 = 0,7 (Boehm y Basili, Sonar) |
| `fig07_calibracion_mu.png` | Calibración de μ con la brecha de comprensión de Anthropic |
| `fig08_calibracion_beta.png` | Calibración de β con la adopción observada por Sonar |
| `fig09_escenarios_deuda_y_adopcion.png` | Deuda y adopción en E0 a E6 (comprobación preliminar) |
| `fig10_H1_segun_forma_ED.png` | H1 según la forma de E_D |

## Cómo reproducir

```bash
cd 04_simulacion && python exportar_series.py && cd ..
python 03_calculos_derivados.py
python 05_figuras.py
```

Requiere Python 3 con numpy, pandas y matplotlib.

## Tipos de respaldo

- **DD**: dato directo de la fuente.
- **DV**: derivado de datos publicados.
- **EQ**: fijado para que E0 arranque en equilibrio.
- **CB**: calibrado en simulación contra una serie observada.
- **SP**: supuesto, con rango amplio en sensibilidad.

## Advertencias

- Sonar, LinearB, CodeRabbit, GitClear y Stripe venden herramientas relacionadas con lo que miden: sus cifras son órdenes de magnitud.
- Stack Overflow 2026 (F25), SWE-bench Pro de septiembre de 2026 (F30) y BenchLM (F31) vienen de prensa o agregadores, no del informe original. Verifiquen esas cifras antes de citarlas en el informe final.
- F02 (LinearB en su página de ayuda) no indica la fecha de los benchmarks.
