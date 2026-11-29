# Fundamentación, demostraciones y validación del modelo

## 1. Problema y frontera (G1)

El deterioro y las fallas de un parque de 100 equipos pueden acumularse a lo largo del tiempo si la reparación no compensa las averías. El mantenimiento preventivo disminuye esa presión mediante la recuperación de salud, aunque aumenta el gasto directo. Pregunta: ¿qué intervalo preventivo proporciona el menor costo total, considerando también la disponibilidad durante 60 meses? Hipótesis: una frecuencia intermedia ofrece un compromiso económico-operativo más favorable que la ausencia de prevención o la prevención intensiva, bajo los supuestos adoptados.

El horizonte de 60 meses permite observar el retardo de 3 meses, varias rondas de las políticas de mantenimiento y la acumulación de costos a cinco años. Es una decisión de modelado, no una vida útil medida.

| Categoría | Variables |
|---|---|
| Endógenas | O, F, S, Cm, Ci, MPe; fallas, reparación, degradación, recuperación, tasa de fallas, fracción en falla, disponibilidad, costos mensuales y acumulados. |
| Exógenas | Intervalo preventivo I, frecuencia determinada por I, N, condiciones iniciales, capacidad y tiempo de reparación, tasas base, sensibilidad, sobrecarga, efectividad, retardo y costos unitarios. |
| Excluidas | Compras, bajas y reemplazos, heterogeneidad de equipos, paradas durante MP, inventario de repuestos, inflación, descuento financiero y restricciones presupuestales que retroalimenten decisiones. |

Los parámetros son supuestos ilustrativos tomados del modelo de Diego y Ana, no estimaciones calibradas con datos de una organización. El sistema cerrado conserva el inventario físico. Los costos son USD nominales sin descuento. El taller solo limita la reparación correctiva; no se impone una capacidad compartida con el preventivo.

## 2. Variables, unidades y ecuaciones (G2/G3)

Notación: O = operativos; F = averiados; q = flujo de fallas (para no confundirlo con F); R = reparaciones; S = salud; MPe = esfuerzo efectivo; f = frecuencia preventiva; N = total de equipos. t en meses.

| Nivel | Inicial | Unidad | Ecuación de balance | Unidad de derivada |
|---|---:|---|---|---|
| O | 96 | equipos | dO/dt = R − q | equipos/mes |
| F | 4 | equipos | dF/dt = q − R | equipos/mes |
| S | 0,85 | adimensional | dS/dt = Rec − Deg | 1/mes |
| Cm | 0 | USD | dCm/dt = cMP + cMC | USD/mes |
| Ci | 0 | USD | dCi/dt = cIn | USD/mes |
| MPe | 0 | 1/mes | dMPe/dt = (f − MPe)/τ | 1/mes² |

| Parámetro | Valor | Unidad | Justificación del supuesto |
|---|---:|---|---|
| N | 100 | equipos | Flota cerrada de referencia |
| F(0) | 4 | equipos | 4 % inicialmente averiado |
| S(0) | 0,85 | adimensional | Condición inicial no perfecta |
| λ₀ | 0,02 | 1/mes | Riesgo basal incluso con salud perfecta |
| σ | 4 | adimensional | La tasa con salud nula es cinco veces la basal |
| δ₀ | 0,025 | 1/mes | Desgaste proporcional basal |
| α | 2 | adimensional | Amplificación de desgaste por fracción averiada |
| η | 0,6 | adimensional | Fracción de brecha recuperable por intervención efectiva |
| τ | 3 | meses | Incorporación gradual de la política |
| Trep | 1,5 | meses | Tiempo medio de reparación |
| C | 4 | equipos/mes | Restricción del taller correctivo |
| Ump | 120 | USD/intervención | Costo preventivo supuesto |
| Umc | 900 | USD/reparación | Costo correctivo supuesto |
| Ui | 600 | USD/(equipo·mes) | Pérdida por inactividad |
| I | 0, 12, 6, 3 | meses | Alternativas de política; 0 significa sin MP |
| Δt | 0,25 | meses | Paso numérico, comprobado en §7 |

### Flujos y auxiliares: unidades

| Ecuación | Comprobación |
|---|---|
| f = 1/I si I > 0; f = 0 si I = 0 | 1/mes |
| λ = λ₀[1 + σ(1 − S)] | 1/mes × adimensional = 1/mes |
| q = Oλ | equipos × 1/mes = equipos/mes |
| R = min(F/Trep, C) | Ambos términos equipos/mes |
| Deg = Sδ₀(1 + αF/N) | adimensional × 1/mes × adimensional = 1/mes |
| Rec = (1 − S)ηMPe | adimensional × adimensional × 1/mes = 1/mes |
| cMP = f O Ump | USD/mes (una intervención por equipo y ciclo) |
| cMC = R Umc | USD/mes (una reparación por equipo restaurado) |
| cIn = F Ui | equipos × USD/(equipo·mes) = USD/mes |
| Disp = O/N; Inact = 100F/N | fracción; porcentaje |
| CT = Cm + Ci | USD |
| (f − MPe)/τ | (1/mes)/mes = 1/mes² |

Los equipos son variables continuas agregadas: una tasa fraccionaria no representa una fracción física de un equipo individual. Los costos unitarios pueden expresarse como USD/equipo intervenido o reparado, respectivamente, para mantener la cancelación dimensional.

## 3. Deducciones estructurales

### Conservación e invariantes

$$\dot O+\dot F=(R-q)+(q-R)=0$$
$$O(t)+F(t)=O(0)+F(0)=96+4=100.$$

La disponibilidad más la fracción de inactividad es 1. En los límites F = 0 y F = N, el flujo neto apunta al interior del intervalo físico. Para S = 0, dS/dt = 0,6 MPe ≥ 0; para S = 1, dS/dt = −δ₀(1 + αF/N) ≤ 0. Con los parámetros base los estados continuos quedan acotados. La implementación discreta se comprueba mediante pruebas, no por asumir estabilidad incondicional de Euler.

### Polaridades y umbral

$$\lambda=0,10-0,08S,\qquad \frac{d\lambda}{dS}=-0,08.$$

Menor salud eleva la tasa de fallas. En S = 1 la tasa es 0,02/mes; en S = 0 es 0,10/mes.

$$Deg=0,025S+0,0005SF,\qquad \frac{\partial Deg}{\partial F}=0,0005S.$$

Para S > 0, una mayor fracción averiada aumenta el desgaste. En la recuperación, ∂Rec/∂S = −0,6 MPe: para MPe > 0 se reduce el margen de recuperación al acercarse a S = 1.

$$R=\min(F/1,5,4),\qquad F_{sat}=4(1,5)=6.$$

Por debajo de 6, R crece con F; por encima, R queda en 4 y la sensibilidad local de R respecto a F es cero. Saturación no equivale automáticamente a crecimiento de F: este crece solo si q > R. El balanceador por reducción de operativos también limita q (q = Oλ): al crecer F, cae O = N − F. Además, la degradación proporcional a S disminuye al caer S. Los diagramas complementarios hacen explícitos estos mecanismos. R1 es reforzador (dos vínculos negativos); B1 y B2 son balanceadores. Sin MP no actúa B1; B2 pierde capacidad incremental al saturarse, pero sigue reparando. En las políticas de 6 y 3 meses la saturación no aparece en la simulación base. No se realizó un análisis formal de dominancia de bucles: esta interpretación es estructural y se apoya en trayectorias.

## 4. Primera iteración de Euler: política cada 6 meses

$$y_{k+1}=y_k+\Delta t\,\dot y_k,\quad \Delta t=0,25$$

A t = 0: f = 1/6, λ = 0,032, q = 3,072, R = 2,666667, Deg = 0,02295, Rec = 0 (MPe inicial cero), cMP = 1.920, cMC = 2.400, cIn = 2.400 USD/mes.

| Nivel | Derivada inicial | Estado en t = 0,25 |
|---|---:|---:|
| O | −0,405333 | 95,898667 |
| F | +0,405333 | 4,101333 |
| S | −0,02295 | 0,8442625 |
| Cm | 4.320 | 1.080 USD |
| Ci | 2.400 | 600 USD |
| MPe | (1/6)/3 = 0,055556 | 0,0138889 |

Se usan simultáneamente los valores del instante inicial en todas las derivadas. Se conserva O + F = 100. El costo total tras un paso es USD 1.680. Se realizan 240 pasos (241 estados, incluido t = 0).

## 5. Equilibrio físico (G4)

Un equilibrio físico tiene dO/dt = dF/dt = dS/dt = dMPe/dt = 0. Los costos acumulados no están en equilibrio si hay gastos: aumentan incluso si los niveles físicos se estabilizan.

Del retardo se obtiene MPe* = f. De la conservación, O* = N − F*. Sea λ* = 0,10 − 0,08 S*.

**Rama no saturada** (F* ≤ CTrep):

$$(N-F^*)\lambda^*=F^*/T_{rep}\quad\Rightarrow\quad F^*=\frac{N\lambda^*}{\lambda^*+1/T_{rep}}.$$

**Rama saturada** (F* ≥ CTrep):

$$(N-F^*)\lambda^*=C\quad\Rightarrow\quad F^*=N-C/\lambda^*.$$

La condición de salud en ambos casos es

$$(1-S^*)\eta f=\delta_0 S^*\left(1+\alpha F^*/N\right).$$

Se sustituye la rama de F* que cumple su condición y se resuelve numéricamente la ecuación escalar mediante bisección en [0,1] para los cuatro escenarios base. El script comprueba los residuos de las ecuaciones. No se afirma una solución general para parámetros arbitrarios ni estabilidad global.

| Intervalo | S* | O* | F* | q* = R* (equipos/mes) | Saturado |
|---|---:|---:|---:|---:|---|
| Sin MP | 0,0000 | 40,0000 | 60,0000 | 4,0000 | Sí |
| 12 meses | 0,5649 | 72,9844 | 27,0156 | 4,0000 | Sí |
| 6 meses | 0,7834 | 94,6975 | 5,3025 | 3,5350 | No |
| 3 meses | 0,8806 | 95,7552 | 4,2448 | 2,8299 | No |

Sin MP, f = MPe = 0 y dS/dt = −0,025 S(1+2F/100) < 0 si S > 0. En equilibrio S* = 0 y λ* = 0,10. La rama saturada da O* = 4/0,10 = 40, F* = 60, consistente con F* ≥ 6. No significa que a los 60 meses haya exactamente 40 operativos: el resultado a ese tiempo es 46,91. Los resultados del escenario de 6 meses a 60 meses están muy cerca de su equilibrio (O = 94,6973, S = 0,783371). Las pruebas comparan además una simulación a 600 meses con los equilibrios calculados, como verificación numérica, no como horizonte del estudio.

## 6. Comportamiento transitorio y retardo

Con f constante, MPe(0) = 0 y τ = 3:

$$\dot{MP_e}=(f-MP_e)/\tau\quad\Rightarrow\quad MP_e(t)=f(1-e^{-t/\tau}).$$

Esta solución continua alcanza el 63,2 % de f en t = τ, no el 100 %. Para Euler, el resultado discreto exacto de esa recurrencia es:

$$MP_{e,k}=f[1-(1-\Delta t/\tau)^k].$$

La prueba automatizada compara esta fórmula con todos los nodos de la trayectoria de Python. A t = 0 el costo preventivo empieza a acumularse, aunque la recuperación aún sea cero: hay una demora de efecto, no de gasto. En el escenario semestral, la salud baja inicialmente desde 0,85 hasta 0,77954 en el mes 11,25, y posteriormente se aproxima a 0,78338. Con τ = 6, el mínimo cae a 0,75157. Esto explica el transitorio de la gráfica de salud.

## 7. Validación numérica (G4)

| Δt (meses) | Costo a 60 meses, MP semestral (USD) |
|---:|---:|
| 0,5 | 491.929,31 |
| 0,25 | 491.989,45 |
| 0,125 | 492.017,76 |
| 0,0625 | 492.031,50 |

La diferencia entre 0,25 y 0,0625 meses es USD 42,05 (~0,00855 % del valor con el paso fino). Esto apoya el paso base para el indicador económico; no prueba exactitud ni estabilidad para cualquier parámetro. Para el retardo aislado de Euler, la estabilidad lineal requiere |1 − Δt/τ| < 1; el sistema no lineal completo necesita verificaciones adicionales. Las pruebas incluyen conservación, rangos físicos, costos no decrecientes, ausencia de fallas, ausencia de desgaste y ausencia de MP, mínimo entre escenarios y barrido discreto, convergencia, coincidencia de trayectorias Python/JS con Euler, equilibrio, retardo y sensibilidad.

## 8. Escenarios, sensibilidad y conclusiones (G5)

| Intervalo | Salud final | Disponibilidad media | Costo mant. USD | Costo inactividad USD | Total USD | Meses saturado |
|---|---:|---:|---:|---:|---:|---:|
| Sin MP | 0,0811 | 71,96 % | 211.761 | 1.005.791 | 1.217.552 | 52,25 |
| 12 meses | 0,6062 | 89,32 % | 264.339 | 383.422 | 647.761 | 47,75 |
| 6 meses | 0,7834 | 94,75 % | 302.842 | 189.147 | 491.989 | 0 |
| 3 meses | 0,8806 | 95,65 % | 386.045 | 156.476 | 542.521 | 0 |

La disponibilidad media se calcula como la media aritmética de los 241 estados registrados, igual que en el motor original; no es una integral temporal exacta. La saturación cuenta los 240 intervalos mediante el estado al inicio de cada uno. Los costos se acumulan mediante Euler:

$$C_T(60)=\int_0^{60}[120 f O(t)+900R(t)+600F(t)]\,dt.$$

La aproximación numérica utiliza una suma de 240 términos multiplicada por Δt. Cada 6 meses reduce el costo respecto a no hacer MP en (1.217.551,77 − 491.989,45)/1.217.551,77 × 100 = 59,59 %. Cada 3 meses cuesta 10,27 % más que cada 6 y aporta 0,91 puntos porcentuales de disponibilidad media adicional. El barrido discreto de 1 a 24,5 meses en pasos de 0,5 encuentra un mínimo en 6,5 meses (USD 491.855,82); el rango coincide con `scripts/analisis.py` (`np.arange(1,25,.5)`). No se demuestra convexidad estricta ni un óptimo global.

### Cambios para anticipar antes de ejecutar

| Cambio (MP cada 6 meses) | Mecanismo | Disponibilidad media | Costo total USD |
|---|---|---:|---:|
| Base | — | 94,75 % | 491.989 |
| C: 4 → 3 | Umbral baja a 4,5; saturación durante 58,5 meses | 85,04 % | 801.366 |
| C: 4 → 5 | El caso base nunca satura; aumentar el límite no cambia el flujo | 94,75 % | 491.989 |
| Trep: 1,5 → 3 | Menor reparación potencial a igual F | 90,01 % | 647.516 |
| Ui: 600 → 750 | Solo cambia el acumulador económico, no los flujos físicos | 94,75 % | 539.276 |
| τ: 3 → 6 | Recuperación inicial más lenta | 94,64 % | 499.216 |

La hipótesis recibe respaldo condicionado a los supuestos. No hay una política que simultáneamente maximice disponibilidad y minimice costo en los cuatro escenarios: el semestral minimiza costo y el trimestral maximiza disponibilidad media. La recomendación semestral prioriza el costo con disponibilidad alta. La falta de datos empíricos, la ausencia de recambio de activos y la omisión del tiempo de parada y capacidad del taller para el MP limitan su aplicación práctica. Con diferentes parámetros puede cambiar el intervalo preferido. No se ha validado el modelo frente a observaciones reales ni ejecutado Vensim en esta revisión.
