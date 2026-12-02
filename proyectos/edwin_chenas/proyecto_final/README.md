# Proyecto final — VitaMayor: seguimiento periódico y detección temprana de riesgos en adultos mayores

**Estudiante:** Edwin Hernán Chenás Escobar
**Asignatura:** Dinámica de Sistemas — Universidad Nacional de Colombia
**Fecha de sustentación:** 1 de diciembre de 2026

## Pregunta
¿Cómo evolucionan en 24 meses las personas con riesgo no detectado, y el tiempo que un riesgo pasa sin detectarse, según la adherencia al seguimiento mensual con VitaMayor?

## Contenido de esta carpeta
| Carpeta / archivo | Qué contiene |
|---|---|
| `documento/documento_modelo.md` | Hipótesis dinámica, frontera, supuestos, origen de parámetros, ecuaciones, bucles, verificación, resultados, sensibilidad y limitaciones |
| `documento/presentacion.pdf` | Diapositivas de la sustentación |
| `documento/guion_sustentacion.pdf` | Guion de la exposición con evidencias |
| `diagramas/diagrama_causal.png` | Diagrama causal con polaridades, bucles B1, B2, R1 y retardo |
| `diagramas/diagrama_niveles_flujos.png` | Diagrama de niveles y flujos (notación de Forrester) |
| `scripts/modelo_vitamayor.py` | Modelo de simulación en Python (método de Euler, dt = 0.25 mes) |
| `scripts/salidas/` | Gráficas: verificación, escenarios A–D y sensibilidad |
| `app_vitamayor/` | Aplicación web VitaMayor (Flask), origen del problema (materia Sistemas Inteligentes) |

## Modelo en resumen
- **Niveles:** SR (sin riesgo), RND (riesgo no detectado), RD (riesgo detectado), B (backlog de evaluaciones vencidas), C (confianza).
- **Flujos:** registro, deterioro, detección, atención, vencidas, recuperadas.
- **Bucles:** B1 (atraso → adherencia), B2 (detección reduce riesgo oculto), R1 (confianza → adherencia, con retardo).
- **Verificación:** equilibrio calculado = simulado (error 0.0000 %), condiciones extremas, paso de integración (error 0.17 %).
- **Escenarios (RND a 24 meses):** A sin seguimiento 91 · B 25 % 5.3 · C 60 % 4.3 · D 90 % 3.5.

Los datos son **simulados**: los parámetros son supuestos declarados (ver `documento_modelo.md`, sección 0.2).

## Cómo ejecutar el modelo
```bash
cd scripts
pip install -r requirements.txt
python modelo_vitamayor.py          # verificaciones, escenarios y sensibilidad (PNG en salidas/)
python modelo_vitamayor.py --live   # ventana con sliders para cambiar parámetros en vivo
python modelo_vitamayor.py --A0 0.8 --p_det 0.9   # corrida con parámetros propios
```

## Uso de IA
Se usó IA (Claude) para estructurar el modelo, escribir el código, los diagramas y el material de apoyo. El estudiante verificó el equilibrio, las condiciones extremas y el paso de integración, y sustentó cada ecuación.
