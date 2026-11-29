# Fuentes y parámetros para el modelo de deuda técnica e IA

Proyecto de dinámica de sistemas: deuda técnica, velocidad de entrega y sobreconfianza en agentes de IA en equipos de desarrollo de software.
Fecha de la búsqueda: 17 de noviembre de 2026.

## Cómo usar este archivo

- **Valor base**: constante del escenario de referencia.
- **Rango**: límites para el análisis de sensibilidad (Monte Carlo o barrido de parámetros).
- Los rangos marcados como **(supuesto)** no vienen de una fuente; son propuestas.
- Unidad de tiempo sugerida: mes. Horizonte: 36 a 60 meses, para que se vean los efectos retardados de la deuda.

## Estructura del modelo

- **Niveles (stocks):** Valor entregado, Deuda técnica, Confianza en la IA.
- **Flujos y auxiliares:** Adopción de IA, Productividad, Generación de deuda, Refactorización, Verificación, Fallos en producción.
- **Bucles:**
  - R1: la deuda engendra deuda (Deuda técnica → Generación de deuda).
  - B1: la deuda frena la productividad (Deuda técnica → Productividad, −).
  - B2: refactorizar retira deuda (Deuda técnica → Refactorización → Deuda técnica, −).
  - B3: los fallos reducen la confianza, con retraso (Deuda técnica → Fallos → Confianza, −).
- **Canal de sobreconfianza:** la productividad percibida es mayor que la real, así que la confianza sube, la verificación baja y entra más deuda.

## Tabla consolidada de parámetros

| # | Parámetro | Valor base | Rango para sensibilidad | Unidad | Rol en el modelo | Fuente |
|---|---|---|---|---|---|---|
| 1 | Multiplicador de productividad por IA (tareas completadas) | 1,26 | 0,84–2,27 | adimensional | Auxiliar sobre la tasa de desarrollo | Cui et al. 2025; METR 2025; Peng et al. 2023 |
| 2 | Duración del pico de velocidad tras adoptar | 2 | 1–3 (supuesto) | meses | Retraso o suavizado del multiplicador | He et al. 2026 |
| 3 | Adopción de IA en el equipo | 0,76 | 0,76–0,90 | fracción | Variable exógena o stock con difusión | DORA 2024 y 2025 |
| 4 | Participación del código de IA en lo confirmado | 0,42 | 0,42–0,65 | fracción | Auxiliar que reparte el flujo de código | Sonar 2026 |
| 5 | Proxy de esfuerzo en refactorización (código movido) | 0,21 sin IA | 0,038–0,25 | fracción de líneas cambiadas | Flujo de pago de deuda | GitClear 2025 y 2026 |
| 6 | Proxy de duplicación (copiar y pegar) | 0,094 sin IA | 0,083–0,157 | fracción de líneas cambiadas | Flujo de generación de deuda | GitClear 2025 y 2026 |
| 7 | Churn a dos semanas (retrabajo temprano) | 0,035 sin IA | 0,033–0,07 | fracción de líneas | Fracción que vuelve como retrabajo | GitClear 2024 |
| 8 | Multiplicador de defectos con IA | 1,41 | 1,09–1,54 | adimensional | Auxiliar sobre la tasa de generación de errores | Uplevel 2024; Faros 2025 y 2026 |
| 9 | Aumento persistente de complejidad / advertencias tras adoptar | +41 % / +30 % | — | % | Entrada al stock de deuda | He et al. 2026 |
| 10 | Elasticidad de la productividad respecto a la complejidad | −0,72 | −0,59 a −1,49 | adimensional | Función de efecto de la deuda sobre la productividad | He et al. 2026 |
| 11 | Fracción de capacidad absorbida por la deuda (inicial) | 0,23 | 0,23–0,42 | fracción del tiempo | Condición inicial del "interés" de la deuda | Besker et al. 2018; Stripe 2018 |
| 12 | Fracción del tiempo dedicada a retirar deuda | 0,20 | 0,10–0,25 (supuesto) | fracción del tiempo | Política de refactorización | McKinsey 2020; Anderson et al. 2026 |
| 13 | Fracción de código de IA verificado antes del commit | 0,48 | 0,30–0,70 (supuesto) | fracción | Filtro de defectos que escapan | Sonar 2026 |
| 14 | Sobreconfianza (productividad percibida − real) | 0,39 | 0,10–0,45 (supuesto) | puntos de proporción | Brecha que reduce verificación y refactorización | METR 2025 |
| 15 | Confianza declarada en la precisión de la IA | 0,33 | 0,29–0,43 | fracción | Condición inicial del stock de confianza | Stack Overflow 2024 y 2025 |
| 16 | Multiplicador del tiempo de revisión por PR | 1,91 | 1,91–5,41 | adimensional | Retraso de revisión (cuello de botella) | Faros 2025 y 2026 |
| 17 | Multiplicador del tamaño del PR | 2,54 | 1,51–2,54 | adimensional | Carga de revisión | Faros 2025 y 2026 |
| 18 | Fracción de código de IA con vulnerabilidad | 0,44 | 0,38–0,45 | fracción | Entrada a la deuda de seguridad | Veracode 2025 y 2026 |
| 19 | Efecto sobre la estabilidad por cada +25 % de adopción | −0,072 | −0,072 a 0 | fracción | Pendiente de la función de efecto sobre la tasa de fallo | DORA 2024 |
| 20 | Tasa de fallo de cambio inicial | 0,10 | 0,05–0,40 | fracción de despliegues | Condición inicial de estabilidad | DORA 2024 (clústeres) |
| 21 | Multiplicador de incidentes por PR | 3,43 | 1,0–3,43 | adimensional | Escenario pesimista de estabilidad | Faros 2026 |
| 22 | Presupuesto de producto nuevo desviado a la deuda | 0,15 | 0,10–0,20 | fracción del presupuesto | Costo económico (salida del modelo) | McKinsey |

### Notas de conversión

- **Parámetro 1:** 19 % más tiempo (METR) equivale a 1/1,19 ≈ 0,84 de productividad. 55,8 % menos tiempo (Peng: 71 frente a 161 minutos) equivale a 161/71 ≈ 2,27.
- **Parámetro 10:** como elasticidad, Productividad = Productividad base × (Complejidad / Complejidad inicial)^−0,72. He et al. reportan que duplicar la complejidad reduce 64,5 % las líneas añadidas (equivale a −1,49), lo que no coincide con una lectura log-log simple del coeficiente (−39 %). Pruebe ambas.
- **Parámetro 11:** forma sugerida: fracción = 0,23 × (Deuda / Deuda inicial)^α, con α entre 0,5 y 1.
- **Parámetro 13 y 18:** fracción de vulnerabilidades que escapa = 0,44 × (1 − fracción verificada).
- **Parámetro 19:** si la adopción pasa de 0 a 100 % (cuatro tramos de 25 %), la estabilidad cae 1 − 0,928⁴ ≈ 26 %. Es correlación de encuesta, no efecto causal.
- **Proxy duplicar/refactorizar (parámetros 5 y 6):** 9,4 / 21 ≈ 0,45 en 2022 frente a 15,7 / 3,8 ≈ 4,1 en 2026.

## Datos de soporte por tema

### Productividad y velocidad

| Estudio | Tipo y muestra | Resultado |
|---|---|---|
| Peng et al. 2023 | RCT de laboratorio, 95 desarrolladores | 55,8 % más rápido con Copilot |
| Cui et al. 2025 | 3 RCT de campo, 4.867 desarrolladores | +26,08 % tareas completadas (EE 10,3 %); +13,55 % commits; más ganancia en menos experimentados |
| METR 2025 | RCT, 16 expertos, 246 tareas en repos maduros | 19 % más lento con IA |
| METR feb. 2026 | Seguimiento, 57 desarrolladores, >800 tareas | −18 % (IC −38 % a +9 %); METR lo declara poco confiable |
| Faros AI 2025 | Telemetría, >10.000 desarrolladores | +21 % tareas, +98 % PR; métricas DORA sin cambio |
| Faros AI 2026 | Telemetría, 22.000 desarrolladores | +33,7 % tareas; +16,2 % PR; bugs +54 %; revisión +441 %; 31 % más PR sin revisión |
| Uplevel 2024 | ~800 desarrolladores (351 con Copilot) | Sin cambio en ciclo ni throughput; +41 % bugs |
| GitClear 2026 | 623 M de cambios | +25 % de velocidad en usuarios intensivos |
| He et al. 2026 | 806 repos con Cursor vs 1.380 control | Líneas: +281 % mes 1, +48 % mes 2, nada después; complejidad +41 %, advertencias +30 % persistentes |

### Calidad del código (GitClear)

| Indicador | Sin IA | Con IA |
|---|---|---|
| Código movido (refactorización) | 25 % (2021); 21 % (2022) | 13 % (2023); <10 % (2024); 3,8 % (2026) |
| Copiar y pegar | 8,3 % (2021); 9,4 % (2022) | 12,3 % (2024); 15,7 % (2026) |
| Bloques duplicados por millón de líneas | 40,3 (2023) | 73,0 (2026, +81 %) |
| Churn a dos semanas | 3–4 % (2020–2021) | 5,5 % (2023); +15 % a 2026 |
| Mantenimiento de código legado | 1,7 % (2023) | 0,46 % (2026, −74 %) |
| Construcciones que ocultan errores | base 2023 | +47 % |

### Estabilidad (DORA)

- 2024: por cada +25 % de adopción, throughput −1,5 % y estabilidad −7,2 %; documentación +7,5 %, calidad de código +3,4 %, revisión +3,1 %.
- 2025: adopción 90 %; la relación con throughput se vuelve positiva; la inestabilidad sigue subiendo.
- Clústeres 2024 (tasa de fallo de cambio): élite 5 %, alto 20 %, medio 10 %, bajo 40 %.

### Confianza y sobreconfianza

- METR 2025: esperaban +24 %, creyeron +20 %, midieron −19 %.
- Perry et al. 2023: con IA escribieron código menos seguro y creyeron más que era seguro.
- Stack Overflow: confianza 43 % (2024) → 33 % (2025); desconfianza 31 % → 46 %; favorabilidad 77 % (2023) → 72 % → 60 %; 66 % frustrados por soluciones "casi correctas"; 45 % dice que depurar código de IA toma más tiempo.
- DORA: poca o ninguna confianza 39 % (2024) → 30 % (2025).
- Sonar 2026: 96 % no confía plenamente; solo 48 % verifica siempre; 38 % dice que revisar código de IA cuesta más.

### Costo de la deuda (línea base)

- Besker et al.: 23 % del tiempo perdido por deuda técnica.
- Stripe: 13,5 h de deuda + 3,8 h de código malo en una semana de 41,1 h (33 % y 42 %).
- McKinsey: deuda = 20–40 % del valor del parque tecnológico; 10–20 % del presupuesto de producto nuevo se desvía a la deuda.

### Seguridad

- Pearce et al. 2022: ~40 % de 1.689 programas vulnerables.
- Veracode 2025: 45 % con vulnerabilidades. 2026 (julio): 56 % aprueba. Octubre 2026: 62 % aprueba, 38 % vulnerable.

## Limitaciones

- Los estudios miden cosas distintas (tiempo, tareas, percepción, telemetría); no se deben promediar.
- GitClear, Faros, Sonar, Uplevel y Veracode venden herramientas relacionadas con lo que miden.
- Solo Cui et al., METR y He et al. tienen diseños causales; DORA es correlación de encuesta.
- Las herramientas cambian rápido; los parámetros pueden variar con el tiempo.
- Ninguna fuente mide la relación confianza → verificación en el tiempo; esa función es un supuesto.
- La página de resultados de Stack Overflow 2025 y el PDF completo de DORA 2025 no se consultaron directamente; sus cifras vienen del blog oficial de Stack Overflow y de prensa especializada.

## Fuentes

### Artículos académicos

1. Peng, Kalliamvakou, Cihon y Demirer (2023). The Impact of AI on Developer Productivity: Evidence from GitHub Copilot. https://arxiv.org/abs/2302.06590
2. Cui, Demirer, Jaffe, Musolff, Peng y Salz (2025). The Effects of Generative AI on High-Skilled Work: Evidence from Three Field Experiments with Software Developers. Management Science. https://papers.ssrn.com/abstract=4945566
3. Becker, Rush, Barnes y Rein (2025). Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity. METR. https://arxiv.org/abs/2507.09089
4. METR (2026). We are Changing our Developer Productivity Experiment Design. https://metr.org/blog/2026-02-24-uplift-update/
5. He, Miller, Agarwal, Kästner y Vasilescu (2026). Speed at the Cost of Quality: How Cursor AI Increases Short-Term Velocity and Long-Term Complexity in Open-Source Projects. MSR 2026. https://arxiv.org/abs/2511.04427
6. Perry, Srivastava, Kumar y Boneh (2023). Do Users Write More Insecure Code with AI Assistants? ACM CCS. https://arxiv.org/abs/2211.03622
7. Pearce, Ahmad, Tan, Dolan-Gavitt y Karri (2022). Asleep at the Keyboard? Assessing the Security of GitHub Copilot's Code Contributions. IEEE S&P. https://arxiv.org/abs/2108.09293
8. Besker, Martini y Bosch (2018). Technical Debt Cripples Software Developer Productivity. https://research.chalmers.se/en/publication/507477 — réplica 2019: https://research.chalmers.se/en/publication/511450
9. Anderson, Parker y Tan (2026). Generative AI and Software Quality Dynamics. International System Dynamics Conference. https://proceedings.systemdynamics.org/2026/papers/P1042.pdf
10. Abdel-Hamid y Madnick. A model of software project management dynamics. MIT Sloan. https://dspace.mit.edu/handle/1721.1/48555
11. Lyneis y Ford (2007). System dynamics applied to project management: a survey, assessment, and directions for future research. System Dynamics Review 23(2–3). https://bvbvf1.bib-bvb.de/vufind/PrimoRecord/cdi_proquest_miscellaneous_31013621
12. Lyneis, J. (2012). Project Dynamics: Feedbacks. MIT ESD.36. https://ocw.mit.edu/courses/esd-36-system-project-management-fall-2012/554b8ec26c472d4d43f0f2b19b4899b0_MITESD_36F12_Lec08.pdf
13. Rahmandad y Hu (2010). Modeling the rework cycle: capturing multiple defects per task. System Dynamics Review 26(4). https://www.academia.edu/320850/Modeling_the_Rework_Cycle_Capturing_Multiple_Defects_Per_Task
14. Repenning y Sterman (2001). Nobody Ever Gets Credit for Fixing Problems that Never Happened. California Management Review 43(4). https://cmr.berkeley.edu/2001/08/43-4-nobody-ever-gets-credit-for-fixing-problems-that-never-happened-creating-and-sustaining-process-improvement
15. Kota. Impact of Generative Artificial Intelligence on Agile Software Development: A System Dynamics Approach. Georgia State University. https://scholarworks.gsu.edu/items/94090076-5330-4a7b-854d-3c7db2661c1c

### Informes de industria y encuestas

1. Google Cloud DORA (2024). Highlights from the 10th DORA report. https://cloud.google.com/blog/products/devops-sre/announcing-the-2024-dora-report — infografía: https://dora.dev/research/2024/2024-DORA-Report-Infographic.pdf
2. Octopus Deploy. Resumen de los clústeres DORA 2024. https://octopus.com/blog/2024-devops-performance-clusters
3. Google Cloud DORA (2025). State of AI-Assisted Software Development. https://cloud.google.com/blog/products/ai-machine-learning/announcing-the-2025-dora-report — resumen en InfoQ: https://www.infoq.com/news/2025/09/dora-state-of-ai-in-dev-2025
4. Stack Overflow (2025). The 2025 Developer Survey results. https://stackoverflow.blog/2025/07/29/developers-remain-willing-but-reluctant-to-use-ai-the-2025-developer-survey-results-are-here
5. ADTmag sobre Stack Overflow 2025. https://adtmag.com/Blogs/WatersWorks/2026/01/Stack-Overflow-Survey.aspx
6. GitClear (2024). Coding on Copilot (resumen en ITPro). https://www.itpro.com/software/ai-coding-assistants-might-speed-up-software-development-but-are-they-actually-helping-produce-better-code
7. GitClear (2025). AI Copilot Code Quality: 2025 Look Back. https://www.gitclear.com/ai_assistant_code_quality_2025_research
8. GitClear (2026). The Maintainability Gap: AI Code Quality in 2026. https://gitclear.com/the_ai_code_quality_maintainability_gap
9. Faros AI (2025). The AI Productivity Paradox Report. https://www.faros.ai/blog/ai-productivity-paradox-report-2025
10. Faros AI (2026). Hallazgos 2026 y DORA 2025. https://faros.ai/blog/key-takeaways-from-the-dora-report-2025
11. Uplevel Data Labs (2024). Estudio sobre Copilot. https://gist.github.com/simonw/862733da36e33b475717321a0aaecbc0
12. Sonar (2026). State of Code Developer Survey. https://www.sonarsource.com/company/press-releases/sonar-data-reveals-critical-verification-gap-in-ai-coding/
13. Veracode (2025). GenAI Code Security Report. https://www.veracode.com/press-release/ai-generated-code-poses-major-security-risks-in-nearly-half-of-all-development-tasks-veracode-research-reveals/
14. Veracode (2026). GenAI Code Security Report (julio). https://www.veracode.com/blog/2026-genai-code-security-report — edición de octubre: https://www.veracode.com/?p=33104
15. Stripe (2018). The Developer Coefficient. https://stripe.com/files/reports/the-developer-coefficient.pdf/
16. McKinsey Digital. Tech debt: Reclaiming tech equity. https://www.mckinsey.com/capabilities/tech-and-ai/our-insights/tech-debt-reclaiming-tech-equity
17. McKinsey Digital. Breaking technical debt's vicious cycle to modernize your business. https://www.mckinsey.com/capabilities/mckinsey-digital/our-insights/breaking-technical-debts-vicious-cycle-to-modernize-your-business
18. CISQ. Technical Debt Simulator (Norton). https://www.it-cisq.org/?p=451
