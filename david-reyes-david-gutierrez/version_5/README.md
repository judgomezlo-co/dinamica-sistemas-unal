# Versión 5: exposición y sustentación

La versión 5 prepara el proyecto para la exposición y la sustentación con la rúbrica del proyecto final (`Proyecto_final_estudiantes.pdf`). Las ecuaciones, los valores y los escenarios son los de las versiones 3 y 4, así que las cifras de resultados no cambian. Lo que cambia es la coherencia entre los diagramas y la implementación, y la evidencia de que la simulación es correcta.

## Contenido

| Archivo | Qué es |
|---|---|
| `proyecto_dinamica_sistemas_V5.tex` / `.pdf` | Documento actualizado. La tabla 1 indica dónde se responde cada criterio de la rúbrica |
| `presentacion.html` | Diapositivas autocontenidas para la exposición de 20 minutos (19 diapositivas, una de referencias y 7 de respaldo) |
| `guia_sustentacion.md` | Preparación para las preguntas individuales (I1 a I3), con predicciones ya verificadas |
| `modelo/modelo.py` | Ecuaciones, escenarios y figuras 01 a 09 |
| `modelo/resultados.py` | Cifras de las tablas de resultados y figura 10 |
| `modelo/verificacion.py` | Nuevo: modo de referencia, dominancia, umbral Φ, comprobaciones y predicciones (figuras 11 a 14) |
| `modelo/interfaz_modelo.py` | Interfaz para cambiar valores y simular en vivo durante las preguntas |
| `modelo/salida_*.txt` | Salidas de los tres scripts; de ahí salen todas las cifras |
| `modelo/diagramas/` | Fuentes del diagrama causal (Graphviz) y del de niveles y flujos |
| `figuras/` | Las 14 figuras de la simulación y los dos diagramas (PDF, SVG y PNG) |

## Cambios frente a la versión 4, por criterio de la rúbrica

- **G1. Problema y delimitación.** El problema se plantea como un comportamiento en el tiempo, con su modo de referencia (fig. 11). Se agrega la pregunta concreta que responde el modelo y se justifica el horizonte de 104 semanas. La frontera dice por qué cada variable es endógena, exógena o excluida.
- **G2. Relaciones causales, realimentación y supuestos.** El diagrama causal se rehízo para que cada flecha sea un término de las ecuaciones. Se quitaron las flechas presión → refactorización y comprensión → uso, se corrigió la polaridad de deuda → pago y se agregaron las que faltaban.
  - Tabla de 23 enlaces, cada uno con mecanismo, ecuación y fuente.
  - Siete bucles, con sus demoras y cuándo domina cada uno.
  - Supuestos justificados uno por uno.
- **G3. Coherencia.** Se agrega el diagrama de niveles y flujos. V pasa a ser el sexto nivel, porque en el código se integra. Se agregan las tablas de condiciones iniciales y de consistencia dimensional.
- **G4. Interpretación.** Nuevos análisis:
  - Dominancia de R1 frente a B1.
  - Umbral analítico de la deuda, Φ: el signo coincide con la simulación en 1.720 de 1.720 pasos.
  - Equilibrio de U.
  - Condiciones extremas. La prueba con N = 0 ahora pasa: se agregó una guarda para V0 = 0, que no cambia ningún resultado.
  - Paso de integración, de Δt = 1 a 0,125.
- **G5. Escenarios, límites y conclusiones.** Respuesta concreta a la pregunta. Los límites ahora dicen hacia dónde sesgan los resultados.
- **G6. Claridad y tiempo.** La presentación tiene un plan de 18:35 y un cronómetro que avisa si el grupo se atrasa.
- **Referencias.** La sección *Referencias* del documento lista todas las fuentes citadas, con autores, año, título y DOI, arXiv o URL. Está separada en método, estudios empíricos, informes y guías. La presentación tiene una diapositiva de referencias (la 20) y la guía de sustentación lista las que cita.
- **Uso de IA.** Sección 11 del documento y diapositiva 18. **Revísenla y ajústenla a cómo usaron la IA realmente.**

## Cómo usar la presentación

Ábranla en el navegador; no necesita internet.

| Tecla | Acción |
|---|---|
| → o espacio | Avanzar |
| ← | Retroceder |
| T | Iniciar o pausar el cronómetro |
| R | Reiniciar el cronómetro |
| N | Notas del expositor |
| F | Pantalla completa |
| B | Ocultar la barra |
| H | Ayuda |

La barra inferior muestra quién expone cada diapositiva y el tiempo planeado acumulado. El reparto propuesto es: David Reyes, diapositivas 1 a 9 (problema, estructura y ecuaciones); David Gutiérrez, diapositivas 10 a 18 (verificación, resultados y conclusiones). Para obtener un PDF, impriman desde el navegador: sale una diapositiva por página.

## Cómo reproducir

```bash
cd version_5/modelo
python3 modelo.py --no-mostrar > salida_modelo.txt         # figuras 01-09
python3 resultados.py > salida_resultados.txt              # cifras y figura 10
python3 verificacion.py > salida_verificacion.txt          # figuras 11-14 y predicciones
python3 interfaz_modelo.py                                 # interfaz en vivo
cd .. && xelatex proyecto_dinamica_sistemas_V5.tex         # dos o tres veces
```

Para regenerar los diagramas (en `modelo/diagramas/`):

```bash
dot -Tdot diagrama_causal.dot > laid.dot
python3 marcar_bucles.py '{"R1":[93,-24],"B4":[187,-231],"B3":[38,-210],"B2":[29,-78],"R3":[-68,-11]}'
neato -n2 -Tpdf final.dot -o ../../figuras/diagrama_causal.pdf      # también -Tsvg y -Tpng
python3 diagrama_niveles_flujos.py                                  # SVG; convertir con rsvg-convert
```
