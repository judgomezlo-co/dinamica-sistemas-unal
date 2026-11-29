# Guía de sustentación — 20 minutos y preguntas

## Secuencia grupal (19 minutos)

| Tiempo | Contenido y evidencia |
|---:|---|
| 2 min | Pregunta, hipótesis y problema dinámico. |
| 2 min | Frontera, supuestos, horizonte y variables con unidades. |
| 2 min | Causal: R1, B1, B2; signos, retardo y saturación. |
| 2 min | Forrester: niveles, flujos, condiciones iniciales y auxiliares. |
| 5 min | Ecuaciones de balance, conservación, saturación, equilibrio físico, primera iteración de Euler y unidades. |
| 2 min | Ejecutar el motor y mostrar la comprobación de convergencia. |
| 3 min | Interpretar trayectorias, comparar costos y realizar un cambio de parámetro. |
| 1 min | Conclusión, límites, datos supuestos y alcance de la recomendación. |

Repartir los temas entre los integrantes según acuerden; ambos deben saber defender todos los elementos. Usar `DEMOSTRACIONES.md` como material de estudio y los diagramas originales junto con los complementarios. No intentar leer todas las fórmulas durante los cinco minutos: mostrar las de balance, flujos y costos, y desarrollar las tres demostraciones centrales (conservación, saturación/equilibrio y Euler). Tener las demás a mano para las preguntas.

## I1: explicar y justificar ecuaciones

**¿Qué significa dO/dt?** Tasa instantánea de cambio de los equipos operativos, en equipos/mes. Reparar suma; fallar resta. La ecuación de F invierte los signos. Al sumarlas se conserva N.

**¿Por qué MIN?** F/Trep es la capacidad potencial requerida, pero el taller solo permite C equipos/mes. Con F = 6 se alcanza la capacidad de 4; después R no crece aunque F aumente.

**¿Por qué 1 − S?** Es la brecha de salud adimensional. Al multiplicarla por η y MPe se obtiene recuperación en 1/mes. Cuanto mayor la salud, menor el margen de recuperación.

**¿Por qué F/N?** Es la fracción fuera de servicio, adimensional, que amplifica el desgaste de acuerdo con el supuesto de sobrecarga.

**¿Por qué un retardo?** La política comienza a generar gasto inmediatamente, pero su efecto sobre la salud se incorpora gradualmente. τ tiene unidades de meses; tras τ se alcanza aproximadamente 63 % del esfuerzo objetivo en el modelo continuo.

**¿Por qué aparecen equipos fraccionarios?** Es un modelo continuo de tasas agregadas, no una simulación individual de fallas.

**¿De dónde salen los parámetros?** Son supuestos ilustrativos de la modelación; no se debe afirmar que se midieron en una empresa. La sensibilidad comprueba cómo depende la conclusión de ellos.

**¿Qué significa equilibrio?** Los niveles físicos no cambian cuando sus flujos se igualan. Los costos acumulados pueden seguir aumentando. Sin MP, S* = 0, λ* = 0,10 y R* = 4; O* = 40, F* = 60. Eso es el largo plazo, no exactamente el mes 60.

## I2: interpretar gráficas y verificar

Abrir `../diagramas/resultados_trayectorias.png`: en la salud se observa la degradación sin MP y el transitorio inicial con prevención. En disponibilidad, el taller saturado no compensa las averías durante parte del horizonte. En costos acumulados, ninguna curva debe bajar: se acumulan gastos no negativos. Explicar qué variable y unidades hay en cada eje.

Abrir `../diagramas/resultados_costos.png`: el escenario de 6 meses tiene menor costo total de las cuatro políticas (491.989 USD); el trimestral mejora la disponibilidad media de 94,75 % a 95,65 %, pero cuesta 50.531 USD más. Sin MP, la inactividad domina el costo. No afirmar que la prevención elimine todas las fallas.

Abrir `../diagramas/resultados_sensibilidad.png`: las barras muestran cambios ante perturbaciones de parámetros, no intervalos estadísticos. Capacidad del taller y tasa basal de fallas merecen atención; algunos costos cambian el resultado económico sin modificar la física.

Verificación que se puede mostrar en vivo: conservación de 100 equipos, primer paso de Euler, reducción del paso de integración y comparación del equilibrio calculado con simulación larga. Ejecutar las pruebas desde el README.

## I3: anticipar un cambio y luego comprobarlo

1. C = 3: el umbral de saturación pasa de 6 a 4,5; aumenta la acumulación de F, puede crecer la sobrecarga y baja la disponibilidad. La simulación semestral da 85,04 % y USD 801.366.
2. C = 5: el escenario semestral original no se satura; no se espera cambio. Confirmar con el motor.
3. Trep = 3: para F = 4, la reparación potencial pasa de 2,667 a 1,333 equipos/mes; aumenta la inactividad. El nuevo umbral de saturación es 12, por lo que menos saturación no implica mejor desempeño.
4. Ui = 750: el costo por equipo-mes crece 25 %; la salud y disponibilidad no cambian porque Ui no retroalimenta las ecuaciones físicas. El costo total pasa a USD 539.276.
5. τ = 6: el esfuerzo tarda más en incorporarse; la salud baja más en el transitorio. Con parámetros base, el equilibrio físico es el mismo porque MPe* = f, pero el costo durante 60 meses aumenta.

## Antes de presentar

- Confirmar con el compañero que ambos utilizarán las cifras reproducibles de este complemento y de los documentos principales actualizados.
- Tener abiertas las gráficas y el motor. Ensayar un cambio sin depender de internet.
- Explicar qué se hizo con IA y cómo se verificó: lectura de ecuaciones, cálculo manual, comparación de trayectorias y pruebas ejecutadas. No atribuir al grupo una revisión que todavía no hayan realizado personalmente.
- Ensayar sin leer y detenerse antes de 20 minutos. En las respuestas individuales: significado, unidades, mecanismo y, cuando sea posible, un cálculo breve.
