# Complemento de verificación y sustentación

Aporte al proyecto de mantenimiento preventivo y correctivo — Dinámica de Sistemas, UNAL. Esta carpeta complementa el modelo original sin sustituir sus archivos, parámetros ni ecuaciones. El motor de Python es la fuente de los resultados numéricos aquí presentados (Euler, 60 meses, paso 0,25 meses).

## Contenido y uso

- [Fundamentación y demostraciones](DEMOSTRACIONES.md): frontera, unidades, supuestos, cálculos y análisis de resultados (G1–G5).
- [Guía de sustentación](GUIA_SUSTENTACION.md): exposición de 19 minutos y preguntas I1–I3.
- [Aclaraciones de consistencia](ACLARACIONES.md): discrepancias observadas en la documentación original y conteo web de saturación. Usar las cifras reproducidas en este complemento durante la exposición.
- [Forrester complementario](forrester_complementario.png) y [causal complementario](causal_complementario.png): versiones de apoyo; los diagramas originales se conservan. Sus archivos DOT permiten editarlos con Graphviz.
- `verificacion.py`: reutiliza el motor existente, calcula equilibrio físico y genera resultados reproducibles.
- `verificacion_sustentacion.json`: resultados obtenidos al ejecutar el script.
- `test_verificacion.py`: nueve pruebas de balances, extremos, políticas, convergencia, equivalencia Python/JS, equilibrio, retardo y sensibilidad.

## Ejecutar desde la carpeta del proyecto

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r sustentacion/requirements.txt
python sustentacion/verificacion.py
python -m unittest discover -s sustentacion -p 'test_*.py' -v
```

Si ya existe un entorno con NumPy, no es necesario crear otro. La prueba de equivalencia con JavaScript requiere Node.js; se omite si no está instalado. Las otras ocho pruebas requieren únicamente Python y NumPy.

Para demostrar sensibilidad en vivo, primero anticipar el resultado y luego ejecutar:

```bash
python sustentacion/verificacion.py --intervalo 6 --parametro capacidad_taller --valor 3
python sustentacion/verificacion.py --intervalo 6 --parametro tiempo_reparacion --valor 3
python sustentacion/verificacion.py --intervalo 6 --parametro costo_inactividad --valor 750
python sustentacion/verificacion.py --intervalo 6 --parametro retraso_mp --valor 6
```

Para mostrar el simulador original, desde la raíz del proyecto:

```bash
python -m http.server 8000 --directory simulador-mantenimiento/simulador-mantenimiento
```

Abrir http://localhost:8000 y seleccionar Euler, 60 meses, dt = 0,25. No hace falta configurar el módulo de IA del simulador para ejecutar el modelo. Verificar la carga de las bibliotecas web antes de exponer; si falla, usar Python. Vensim no es obligatorio en la rúbrica y no fue ejecutado en esta revisión.

## Trazabilidad de la rúbrica

| Criterio | Evidencia |
|---|---|
| G1 | Demostraciones §1: pregunta, frontera y horizonte |
| G2 | Diagramas y demostraciones §2–3: signos, bucles y retardo |
| G3 | Demostraciones §2–4: ecuaciones, unidades y condiciones iniciales |
| G4 | Demostraciones §5–7, verificacion.py y pruebas |
| G5 | Demostraciones §8: escenarios, sensibilidad y límites |
| G6 | Guía de sustentación: secuencia de 19 min |
| I1–I3 | Guía: preguntas y práctica de predicción antes de ejecutar |

La asistencia de IA se utilizó para organizar el complemento, derivar relaciones y preparar pruebas; los resultados se verifican mediante el código reproducible. Los integrantes deben revisar y comprender el contenido antes de presentarlo. No se afirma una calibración empírica ni validación externa del modelo.
