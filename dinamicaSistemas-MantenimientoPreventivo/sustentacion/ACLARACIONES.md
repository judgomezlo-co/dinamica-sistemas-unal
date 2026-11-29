# Aclaraciones para conciliar la documentación original

El objetivo es conservar el trabajo existente. Esta nota identifica qué cifras y afirmaciones deben utilizarse en la exposición. No se sobrescribió ningún archivo original.

| Tema | Aclaración |
|---|---|
| Tabla de políticas de EXPLICACION_FORMULACION.md y PDFs | Las cifras de la guía original (1.607.000, 1.440.000, 445.000 y 475.000 USD) no corresponden al motor con los parámetros base. Usar los valores de DEMOSTRACIONES.md §8, reproducidos con el script original. |
| Ahorro y comparación de políticas | El ahorro semestral frente a Sin MP es 59,59 %, no 72 %. El costo trimestral supera al semestral en 10,27 %; el anual, en 31,66 %. |
| Óptimo | El mínimo de los cuatro escenarios es 6 meses; el mínimo en el barrido discreto (1 a 24,5 meses, paso 0,5) es 6,5 meses. No se demuestra un óptimo global ni convexidad estricta. |
| Euler | Es explícito y condicionalmente estable. La convergencia observada respalda el paso seleccionado para el caso base. RK4 no es idéntico a Euler. |
| Retardo | 3 meses es una constante de tiempo, no una espera fija. |
| Saturación | El JavaScript original suma dt también si el último nodo está saturado; puede sobrecontar 0,25 meses. En el complemento se cuentan solo los 240 intervalos. La diferencia no cambia las trayectorias ni costos. En la exposición usar el conteo del complemento o explicar la diferencia. |
| Costos y unidades | USD/equipo intervenido, USD/equipo reparado y USD/(equipo·mes). Los flujos son USD/mes, no los costos unitarios. |
| Bucle B2 | La saturación impide aumentar las reparaciones por encima de la capacidad, pero no elimina las reparaciones. |
| Vensim | No se comprobó la ejecución ni el chequeo de unidades en Vensim. La evidencia ejecutada corresponde a Python y al motor JavaScript (Euler). |
| Enlaces locales | Algunas rutas Windows de los documentos no son portables; navegar directamente por las carpetas del repositorio. |

El archivo `verificacion_sustentacion.json` registra resultados con las ecuaciones originales. Si el grupo decide integrar estas aclaraciones en los documentos centrales, conviene hacerlo en un commit separado, consensuado con ambos integrantes.
