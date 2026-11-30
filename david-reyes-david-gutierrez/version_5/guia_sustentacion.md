# Guía de sustentación (parte individual, 40 % de la exposición)

En los 10 minutos de preguntas el profesor elige a quién pregunta y sobre cualquier parte del modelo. Cada uno responde al menos tres preguntas cortas: **explicar** una relación, ecuación o supuesto (I1), **interpretar** una gráfica y decir cómo se verificó (I2) y **anticipar** qué pasa si cambia un parámetro (I3). Esta guía tiene una respuesta corta para cada caso. Todas las cifras salen de `modelo/salida_resultados.txt` y `modelo/salida_verificacion.txt`.

Antes de la exposición: abrir `python3 modelo/interfaz_modelo.py` y dejarla lista. Ensayar con el cronómetro de `presentacion.html` (tecla T): el plan suma 18:35.

---

## 1. Datos que hay que saber de memoria

| Qué | Valor |
|---|---|
| Equipo, horizonte y paso | 6 personas, 104 semanas (t = 0 en octubre de 2025), Euler con Δt = 0,25 semanas |
| Proyectos | 4 de 216 tareas, que empiezan en las semanas 0, 26, 52 y 78 |
| Tarea | Un PR fusionado |
| Niveles | B backlog, C completadas, D deuda, K confianza, U comprensión, V velocidad percibida |
| Arranque de E0 | Des = 8,30 tareas/sem; Gen = 0,94 y Pago = 0,92: equilibrio; P = 1 |
| Arranque de E1 | Des = 10,46 tareas/sem (+26 %, Cui et al.); Φ = 1,66 |
| Deuda final (tabla E_D) | E0 12 · E1 60 · E2 0 · E3 0 · E4 40 · E5 58 · E6 0 |
| Duración total (tabla E_D) | E0 100,75 · E1 79,5 · E2 59,5 · E3 63 · E4 71 · E5 75,75 · E6 55,5 semanas |
| Con la elasticidad | E1 cae bajo E0 en la semana 30 y entrega 644 de 864 tareas; B1 domina desde la semana 18,75 |
| Umbral de la deuda | Φ = (1−f)(1+gaM)·δ_ef·(1−r)/f; f* = 15,6 % para E1 en t = 0 |
| Monte Carlo | H1 en 16 % de 200 corridas (mezcla), 6,5 % (tabla), 25 % (elasticidad) |

---

## 2. Explicar el modelo (I1)

Formato de respuesta: **qué representa → unidades → por qué se modeló así → fuente**.

**Tasa de desarrollo.** `Des = N·p0·(1−f)·(1+g·a·M)·E_D(D/B0)`, en tareas/semana. Es la capacidad del equipo (personas × tareas por persona y semana) menos la fracción para refactorizar, multiplicada por la ganancia de la IA y frenada por la deuda. g = 1,4 sale de exigir +26 % en t = 0 (Cui et al.): 0,26/(0,42 × 0,44). Es multiplicativa porque la IA acelera el trabajo que el equipo es capaz de hacer, y la deuda frena todo el trabajo, con o sin IA.

**Generación de deuda.** `Gen = Des·[δh(1−a) + δIA(1−M)·a]·(1−r)`, en tareas de retrabajo/semana. Cada tarea deja deuda: δh si es manual y δIA·(1−M) si es con IA. δh = 0,21 se fijó para que E0 arranque en equilibrio; δIA = 0,64 para que al inicio una tarea con IA deje 1,7 veces más deuda (CodeRabbit). El factor (1−M) representa que cada versión del modelo deja menos defectos. El factor (1−r) representa que la revisión atrapa defectos antes de fusionar.

**Pago de deuda.** `Pago = min(D/Δt, N·p0·f·E_D)`. La fracción f de la capacidad se dedica a refactorizar, y también la frena la deuda. El mínimo solo impide pagar más deuda de la que hay. Ojo: con más deuda se paga *más lento*, así que deuda → pago es negativo.

**Confianza.** `dK/dt = (K* − K)/τK`, con τK = 8 semanas y `K* = K0 + α(V/V0 − 1) + β·M − γ·I`. Es un ajuste de primer orden hacia una meta: igual que la temperatura que se acerca a la del ambiente. La meta sube si el equipo ve más velocidad o el modelo es mejor, y baja con los incidentes. τK = 8 porque He et al. ven que la ganancia se disipa en unos 2 meses. K es confianza *operativa* (lo que se delega sin verificar), no la que la gente declara en encuestas.

**Comprensión.** `dU/dt = λ(1−a)(1−U) − μ·a·(1−r)·U`, en 1/semana. Se aprende cuando se escribe el código a mano y se erosiona cuando se delega sin revisar. μ = 0,017 está calibrado para que con uso intensivo U caiga 17 puntos en 26 semanas, la brecha del ensayo de Anthropic. Equilibrio: U* = λ(1−a)/[λ(1−a) + μa(1−r)]; sin IA, U* = 1.

**Rigor de revisión.** `r = r0·U·(1−κK)·E_P(P)`, adimensional. r0 = 0,6: las revisiones detectan el 60 % de los defectos (Boehm y Basili). Baja si el equipo entiende menos el código, si confía más en la IA o si va atrasado (P > 1).

**Velocidad percibida.** `dV/dt = (Des − V)/τV`, τV = 4 semanas. Es un retardo de información de primer orden: el equipo no ve la velocidad de hoy sino un promedio reciente. Es un nivel porque se integra.

**Presión de plazo.** `P = B/(Tr·Des_pot)`, adimensional: tareas pendientes entre lo que el equipo puede hacer en las semanas que quedan. P = 1 es ir justo a tiempo.

**Supuestos que pueden preguntar**

- *¿Por qué la deuda no se reinicia en cada proyecto?* Porque vive en la base de código, que se reutiliza. Es lo que permite probar H2.
- *¿Por qué E0 parte en equilibrio?* Para que cualquier cambio en E1–E6 se deba a la IA o a la política y no a un arranque desbalanceado.
- *¿Por qué K queda fija en E0?* Sin IA no hay evidencia con qué ajustarla. Si se deja libre, sube por βM y baja la revisión aunque nadie use IA.
- *¿Por qué no hay flecha comprensión → uso de IA?* El uso depende solo de la confianza (a = a_max·K). La dependencia es plausible, pero no hay dato para calibrarla: está excluida y se declara como límite.

**Polaridades y bucles**

- Regla: número par de enlaces negativos → reforzador; impar → compensador.
- R1: K → a → Des → V → K, todo +, así que es reforzador.
- B1: K → a → Gen → D → E_D (−) → Des → V → K, un negativo, así que es compensador.
- R2: D → E_D (−) → Des → P (−) → r (−) → Gen → D, cuatro negativos, así que es reforzador. Solo actúa si P > 1.

---

## 3. Leer las gráficas y explicar cómo se verificó (I2)

Formato: **qué variable, en qué unidades → qué hace → qué estructura lo produce → cómo sabemos que está bien**.

- **Niveles (fig. 01).** El backlog de E1 se vacía unas 5 semanas antes en cada proyecto (R1). La deuda sube en dientes de sierra: crece mientras hay backlog, porque Φ > 1, y baja en las semanas sin backlog, porque se paga sin generar. U baja de 0,90 a 0,77 por erosión. K cae cuando se acaba el backlog porque Des = 0 hace caer V: es un artefacto conocido.
- **Dominancia (fig. 12).** Mide (1+gaM) × E_D(E1)/E_D(E0). Con la tabla está entre 1,16 y 1,36 y siempre domina R1. Con la elasticidad baja de 1 en la semana 18,75 y domina B1. La entrega acumulada cruza a E0 hasta la semana 30, porque el nivel arrastra la ventaja ganada.
- **Umbral (fig. 13).** Si Φ > 1 la deuda crece. E2, E3 y E6 quedan por debajo de 1, salvo en tramos del primer proyecto. Verificación: el signo coincide con la simulación en 1.720 de 1.720 pasos, y en E0 Φ(0) = 1,01 confirma el equilibrio.
- **Escenarios y políticas (figs. 03 y 07).** Las políticas eliminan la deuda y acortan los proyectos. E3 deja la comprensión más baja (0,61) porque refactoriza sin revisar.
- **H2 (fig. 05).** La deuda heredada crece (22; 35,6; 46,5; 54,7), pero las duraciones de E1 no crecen porque la mejora de M lo compensa. Con M constante sí crecen (20,25 → 25,5).
- **Sensibilidad (fig. 10).** δIA y f son los parámetros que más mueven E1; τK casi nada.
- **Monte Carlo (fig. 09).** La banda del 90 % de E1 − E0 en la semana 104 va de −136 a +126 tareas: contiene el cero.

**Cómo se verificó la simulación (fig. 14)**

1. Equilibrio inicial calculado y comprobado.
2. Paso de integración: con Δt = 1; 0,5; 0,25 y 0,125 la deuda final de E1 da 60,06; 60,09; 60,11 y 60,12.
3. Condiciones extremas: sin IA y con K fijo se reproduce E0 exactamente. Con N = 0 no hay desarrollo y D se queda en 22. Con f = 1 la deuda llega a 0 en 2,25 semanas. Con revisión perfecta llega a 0 en la semana 21.
4. U sigue a U* con retraso.
5. Unidades: tabla de consistencia dimensional del documento.

---

## 4. Anticipar el efecto de un cambio (I3)

Método: **primero razonar con la estructura, luego ejecutar.** Para la deuda, calcular cómo cambia Φ = (1−f)(1+gaM)·δ_ef·(1−r)/f: si sube, la deuda crece más; si cruza 1, cambia de sentido. Para la velocidad, ver el multiplicador (R1) y el freno E_D (B1). Para la confianza, ver K*.

Resultados verificados (E1, tabla E_D; base: D final 60,1; duración total 79,5; U 0,77; K 0,60):

| Cambio | Razonamiento | Resultado |
|---|---|---|
| f 0,10 → 0,15 | Φ(0) baja de 1,66 a 1,04, casi el umbral | D 10,4; duración 72,25 |
| f 0,10 → 0,05 | Φ(0) = 3,50 | D 98,1; duración 83,25 |
| κ 0,3 → 0,6 | La confianza recorta más la revisión: Φ(0) = 1,89 | D 76,4; duración 85; rigor medio 0,32 |
| δIA ÷ 2 | δ_ef baja: Φ(0) = 1,20 | D 8,3; duración 67,25 |
| δIA × 1,5 | Φ(0) = 2,12 | D 92,3; duración 86,75 |
| g 1,4 → 0,7 | R1 más débil: menos velocidad; la deuda casi igual (menos tareas, pero Φ(0) = 1,49) | Duración 94; D 58,3 |
| g 1,4 → 2,1 | R1 más fuerte | Duración 69,75; D 61,5 |
| τK 8 → 4 o 16 | Solo cambia qué tan rápido K sigue a K*; nada cambia de sentido | D 61,7 / 58,1; duración ≈ 79,5 |
| D0 22 → 43 | Φ no depende de D: la deuda crece igual, pero desde más arriba, y frena más | D 83; duración 86 |
| μ × 2 | Más erosión: baja U, luego r, luego sube la deuda (B4) | U 0,65; D 69,3 |
| λ × 2 | Más aprendizaje: sube U y r | U 0,85; D 54,9 |
| r0 0,6 → 0,8 | (1−r) baja: Φ(0) = 1,18 | D 32,2; duración 71,25 |
| Piso de r = 0,5 | Φ(0) = 1,55 y no deja caer r | D 36,8; duración 74 |
| M constante | δ_ef no baja y el multiplicador no sube | D 77,3; duración 93 |
| γ 1 → 3 | Los incidentes pesan más (B3): baja K, luego a, luego la deuda; también la velocidad | K 0,40; D 38,9; duración 85,75 |
| Forma de E_D: elasticidad | El freno no tiene piso: B1 domina | E1 cae bajo E0 en la semana 30 |

Si el resultado al ejecutar no coincide con lo predicho, explicar por qué. Casi siempre es por las semanas sin backlog o porque el efecto pasa por un nivel que tarda.

---

## 5. Preguntas difíciles probables

- **¿Por qué no se acepta H1 si la elasticidad la muestra?** El criterio exige la mayoría de las corridas Monte Carlo y solo se cumple en 6,5 % a 25 %. Que no se acepte no prueba que sea falsa: la forma de E_D no está calibrada.
- **¿Cuál bucle domina?** Depende de E_D. Con la tabla, R1 los dos años; con la elasticidad, B1 desde la semana 18,75. B2 y R3 se anulan en el signo.
- **¿Hay demoras?** Sí: τV = 4 en la percepción, τK = 8 en la confianza, la acumulación de deuda y la comprensión (1/λ = 20 semanas).
- **¿Por qué 104 semanas?** Cuatro proyectos para probar H2, unas 5 constantes de tiempo de U, y no más allá de los datos de M.
- **¿Qué pasa si revisar cuesta tiempo?** E2 y E6 serían menos rápidos: su ventaja actual es un límite superior.
- **¿Por qué la deuda no tiene equilibrio?** E_D frena por igual la entrada y la salida, así que se cancela en el signo. Es distinto del tanque del curso, donde la salida crece con el nivel.

---

## 6. Uso de IA (pueden preguntarlo)

Ajusten esta parte a cómo la usaron realmente. Según el documento (sección 11):

- Se usó IA para buscar fuentes, proponer cálculos, programar los scripts, generar los diagramas y redactar.
- Cada cifra quedó con su URL. Cada línea de código se cotejó con una ecuación. Cada flecha se cotejó con su término y su fuente.
- La verificación encontró errores reales: μ = 0,04 duplicaba la brecha medida; dos flechas no tenían ecuación; la polaridad deuda → pago estaba invertida; V era un nivel y estaba declarada como auxiliar.

---

## 7. Referencias citadas en esta guía

La lista completa, con las URL, está en la sección *Referencias* de `proyecto_dinamica_sistemas_V5.pdf`.

- Anthropic (2026). Shen, J. H. y Tamkin, A. *How AI impacts skill formation*. [arXiv:2601.20245](https://arxiv.org/abs/2601.20245)
- Boehm, B. y Basili, V. R. (2001). Software defect reduction top 10 list. *Computer*, 34(1), 135–137. [doi:10.1109/2.962984](https://doi.org/10.1109/2.962984)
- CodeRabbit (2025). [*State of AI vs Human Code Generation Report*](https://www.coderabbit.ai/blog/state-of-AI-vs-human-code-generation-report).
- Cui, Z., Demirer, M., Jaffe, S., Musolff, L., Peng, S. y Salz, T. (2025). The effects of generative AI on high-skilled work. *Management Science*. [doi:10.1287/mnsc.2025.00535](https://doi.org/10.1287/mnsc.2025.00535)
- He, H., Miller, C., Agarwal, S., Kästner, C. y Vasilescu, B. (2026). Speed at the cost of quality: How Cursor AI increases short-term velocity and long-term complexity in open-source projects. MSR '26. [arXiv:2511.04427](https://arxiv.org/abs/2511.04427)
