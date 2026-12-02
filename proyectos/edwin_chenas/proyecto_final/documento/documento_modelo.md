# Guía de defensa — Modelo VitaMayor (Dinámica de Sistemas)

## 0. Hipótesis dinámica (comportamiento esperado en el tiempo)
**Pregunta reformulada:** ¿cómo evolucionan en 24 meses las personas con riesgo no detectado (RND) y el tiempo que un riesgo pasa sin ser detectado, según la adherencia al seguimiento con VitaMayor?

**Comportamiento de referencia que espero (antes de simular):**
- **Sin seguimiento (A):** nadie se detecta. RND crece sin límite y el tiempo sin detectar se alarga indefinidamente.
- **Con seguimiento (B, C, D):** RND baja desde 15 y se estabiliza cerca de 3–5 personas; no llega a cero porque siempre entran personas que se deterioran.
- **RD (detectado):** sube al inicio (se destapa el riesgo oculto acumulado) y luego baja hasta un equilibrio, porque se va atendiendo.
- **Backlog B:** sube al inicio (las evaluaciones se atrasan) y luego baja, porque el atraso activa recordatorios (bucle B1).
- **Mayor adherencia → menos RND y menor tiempo sin detectar, con rendimientos decrecientes.**

**Mecanismo que lo explica:** B2 (detectar reduce lo oculto) y B1 (el atraso corrige la adherencia) estabilizan el sistema; R1 (la confianza sube la adherencia) lo empuja un poco, con retardo.

**Lo que muestra la simulación (confirma la hipótesis):** RND(24) = 91 (A), 5.3 (B), 4.3 (C), 3.5 (D). Tiempo sin detectar a 24 meses = 35, 2.05, 1.65 y 1.34 meses.

**Frontera.** *Incluye:* registro, deterioro, detección, atención, evaluaciones vencidas, adherencia, confianza. *Excluye:* causas clínicas del deterioro, costos, capacidad del equipo de salud, mortalidad, calidad del cuidador. *Horizonte:* 24 meses, porque el seguimiento es mensual y en 2 años se ven varios ciclos y el sistema se estabiliza.

## 0.1 Supuestos del modelo
1. Población pequeña y homogénea: todas las personas se deterioran a la misma tasa.
2. El deterioro es proporcional a los sanos (SR · tasa_det).
3. Cada evaluación detecta el riesgo con probabilidad fija p_det.
4. Atención = salida del sistema (no se modela recuperación ni reingreso).
5. El atraso en evaluaciones activa recordatorios y sube la adherencia (saturación tipo Michaelis-Menten).
6. La confianza se forma con retardo según la fracción de riesgo ya identificada.
7. Registro constante en el tiempo.

## 0.2 Origen de los parámetros (qué es dato, qué es supuesto)
**Honestidad ante todo:** la app solo tiene personas de prueba, así que ningún parámetro está calibrado con datos reales. Por eso se justifican por su origen y se prueba cuánto importan con sensibilidad.

| Parámetro | Valor | Origen | Cuánto importa (±20 % en RND(24)) |
|---|---|---|---|
| A0 (escenarios) | 0.25 / 0.60 / 0.90 | **De tu entrega en papel** (escenarios B, C, D) | ±0.35 |
| periodo | 1 mes | **Del diseño del proyecto** (seguimiento mensual) | ±0.95 |
| p_det | 0.80 | Supuesto ligado a las reglas de alerta de VitaMayor (puntaje bajo, caída entre evaluaciones); no validado clínicamente | +1.13 / −0.74 |
| tasa_det | 0.05 /mes | Supuesto de orden de magnitud. La app mide el cambio como ΔP = P(t) − P(t−1); con los datos de demostración da valores más altos pero no representativos | −0.29 / +0.16 |
| registro | 2 personas/mes | Supuesto: centro pequeño | ±0.41 |
| t_at | 1 mes | Supuesto: atención dentro del ciclo mensual | ±0.03 |
| t_rec | 2 meses | Supuesto de modelado | ±0.06 |
| K | 50 evaluaciones | Supuesto de modelado (fuerza de los recordatorios) | ±0.06 |
| g, tau_c | 0.2 ; 3 meses | Supuesto de modelado (confianza) | ±0.05 y ~0 |
| Amax | 0.95 | Supuesto: nadie cumple al 100 % | — |
| Condiciones iniciales | SR=80, RND=15, RD=5, B=0, C=0 | Supuesto: población de ejemplo de 100 personas | — |

**Cómo defenderlo si preguntan:** "Los parámetros que más mueven el resultado son p_det, periodo y registro. Periodo y los escenarios de adherencia vienen de mi diseño y de mi entrega previa; p_det y registro son supuestos que declaro y que variaría con datos reales. Los demás casi no cambian la conclusión".

## 0.3 Equivalencia con mi entrega en papel
| En mi hoja manuscrita | En el modelo | Nota |
|---|---|---|
| Sin riesgo | **SR** | igual |
| Riesgo no detectado | **RND** | igual |
| Riesgo detectado | **RD** | igual |
| Backlog de evaluaciones pendientes | **B** | igual |
| Flujo de riesgo (entrada) | **Registro** | igual |
| Deterioro, Detección, Atención | **Deterioro, Detección, Atención** | iguales |
| Evaluaciones programadas y realizadas | **Vencidas = Programadas − Realizadas**, y **Recuperadas** | Programadas = N/periodo; Realizadas = Programadas · A |
| Adherencia (auxiliar) | **A** | igual; ahora depende de B y de C |
| Tasa de alertas (auxiliar) | **p_det** | probabilidad de que una evaluación genere la alerta/detección |
| Tiempo sin evaluar (auxiliar) | **B** (backlog) y el indicador **tiempo sin detectar = RND / Deterioro** | el backlog mide evaluaciones atrasadas; el indicador mide meses de riesgo sin detectar |
| Escenarios A, B, C, D | **A, B, C, D** | iguales (A: Amax = 0) |
| — | **C (confianza)** | **Agregado** para formalizar el bucle reforzador R1 |

**Qué decir:** "Mantuve los niveles, flujos y escenarios de mi entrega. Las auxiliares 'tasa de alertas' y 'tiempo sin evaluar' las formalicé como p_det y como backlog más el indicador de tiempo sin detectar, y agregué la confianza para tener un bucle reforzador explícito".

## 1. Pregunta, frontera, horizonte (resumen)
- **Pregunta:** ¿cómo cambia en el tiempo la cantidad de personas con riesgo NO detectado según qué tan seguido se hace el seguimiento con VitaMayor?
- **Endógenas:** SR, RND, RD, B (backlog), adherencia, confianza.
- **Exógenas (parámetros):** registro, tasa_det, p_det, t_at, periodo, t_rec, K, A0, Amax, g, tau_c.
- **Excluidas:** causas clínicas del deterioro, costos, calidad del cuidador, mortalidad.
- **Horizonte:** 24 meses (el seguimiento es mensual; en 2 años se ven varios ciclos y el sistema ya se estabiliza). dt = 0.25 mes (error 0.17 % frente a dt = 0.01).

## 2. Niveles (stocks) y qué significa cada ecuación
| Ecuación | Significado |
|---|---|
| SR' = registro − deterioro | Entran personas sanas; salen al deteriorarse |
| RND' = deterioro − detección | Deterioradas que nadie ha visto aún |
| RD' = detección − atención | Detectadas, esperando atención |
| B' = vencidas − recuperadas | Evaluaciones programadas que no se hicieron |
| C' = (RD/(RND+RD) − C)/tau_c | Confianza: se forma con retardo según qué fracción del riesgo ya se identificó |
| deterioro = SR·tasa_det | Proporcional a los sanos (1/mes) |
| detección = RND·A·p_det/periodo | Evaluaciones por persona (1/periodo) × las que sí se hacen (A) × prob. de detectar |
| atención = RD/t_at | Retardo de primer orden |
| vencidas = N·(1−A)/periodo | Evaluaciones programadas que no se hicieron |
| recuperadas = B/t_rec | Se ponen al día en t_rec meses |
| A = A0e + (Amax−A0e)·B/(B+K) | Adherencia sube con el atraso (recordatorios); saturación |
| A0e = min(Amax, A0 + g·C) | La confianza sube la adherencia base |

## 3. Bucles
- **B1 (balanceador):** más backlog B → más adherencia A → menos vencidas → menos B. Domina al inicio (mes 0–5: B sube y A se corrige rápido).
- **R1 (reforzador):** más riesgo identificado → más confianza C → más A0e → más detección → más riesgo identificado. Es débil (g = 0.2, retardo 3 meses); por eso C se estabiliza ~0.4.
- **B2 (balanceador):** más RND → más detección (RND·A·p) → menos RND. Es el que fija el equilibrio de RND.
- **B3:** más SR → más deterioro → menos SR.
- **Retardos:** t_at (1 mes), tau_c (3 meses), t_rec (2 meses), periodo (1 mes).
- **Dominancia:** al inicio B1 y B2; en el largo plazo B2 + B3 fijan el equilibrio, R1 solo lo desplaza un poco.

## 4. Verificación (qué mostrar)
1. **Equilibrio calculado a mano:** SR* = registro/tasa_det = 40; RD* = registro·t_at = 2; RND* = registro·periodo/(A*·p_det). Coincide con la simulación a t = 400 (error 0.0000 %).
2. **Condiciones extremas:** A = 0 → RD = 0 y RND crece 2 p/mes (= registro); A = 1 → B = 0; tasa_det = 0 → RND y RD → 0. Conservación: N(24) = N0 + registro·t − atenciones (exacto).
3. **dt:** 1 → 0.01 mes, RND(24) cambia de 4.255 a 4.285 (0.7 %); con dt = 0.25 el error es 0.17 %.

## 5. Resultados (RND a 24 meses; meses sin detectar)
| Escenario | RND(24) | Meses sin detectar | B(24) |
|---|---|---|---|
| A sin seguimiento | 91.0 (crece sin parar) | 35 | 278 |
| B adherencia 25 % | 5.3 | 2.05 | 46 |
| C adherencia 60 % | 4.3 | 1.65 | 27 |
| D adherencia 90 % | 3.5 | 1.34 | 6 |
**Conclusión:** el seguimiento es lo que cambia todo (A vs B–D). Pasar de 25 % a 90 % mejora, pero con rendimientos decrecientes, porque B1 ya corrige la adherencia baja.

## 6. Sensibilidad (±20 %, efecto en RND(24))
p_det (+1.13 / −0.74) > periodo (±0.95) > registro (±0.41) > A0 (±0.35) > tasa_det > t_rec, K, g, t_at, tau_c (casi nulos).
**Lectura:** lo que más importa es la *calidad de la detección* (p_det) y *qué tan seguido se evalúa* (periodo), no el retardo de atención.

## 7. Predicciones para la pregunta individual (antes de correr)
| Si… | Predicción | Por qué |
|---|---|---|
| p_det ↑ | RND ↓ | RND* = registro·periodo/(A·p_det) |
| periodo ↑ (evaluar cada 2 meses) | RND ↑ (≈ el doble en equilibrio) | menos evaluaciones por persona |
| registro ↑ | SR*, RND*, RD* ↑ | más gente entra; SR* = registro/tasa_det |
| tasa_det ↑ | SR* ↓, RND ↑ al inicio | se deteriora más rápido; pero RND* casi no depende de tasa_det (depende de registro; solo entra por A) |
| t_at ↑ | RD* ↑ (= registro·t_at); RND casi igual | la atención no afecta a RND |
| A0 = 0 y Amax = 0 | RND crece sin límite | sin evaluaciones no hay detección |
| g ↑ | C ↑, RND ↓ ligeramente | R1 más fuerte |

## 8. Limitaciones (honestas)
- Parámetros supuestos, no calibrados con datos reales (app con pocos usuarios); se podrían estimar de la exportación CSV (tasa_det = caída media del puntaje por mes).
- Atención = salida del sistema (no se modela recuperación ni reingreso).
- Adherencia y confianza con forma funcional simple (saturación tipo Michaelis-Menten).
- No hay costos ni capacidad del equipo de salud.

## 9. Uso de IA (declarar)
La IA ayudó a estructurar el modelo, escribir el código y esta guía. Yo verifiqué: equilibrio calculado a mano, condiciones extremas y dt. La app VitaMayor viene de la materia Sistemas Inteligentes (semestre anterior); aquí se usa como fuente del problema.
