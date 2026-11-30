# Dinámica de Sistemas: Gestión de Mantenimiento Preventivo vs. Correctivo en un Parque Tecnológico

[![Universidad Nacional de Colombia](https://img.shields.io/badge/Universidad-Nacional%20de%20Colombia-003366?style=for-the-badge)](https://unal.edu.co/)
[![Curso](https://img.shields.io/badge/Asignatura-Dinámica%20de%20Sistemas-17b978?style=for-the-badge)](#)
[![Simulador Web](https://img.shields.io/badge/Demo%20en%20Vivo-OnRender-46E3B7?style=for-the-badge&logo=render&logoColor=white)](https://matenimientopreventivo-simulacion.onrender.com/)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Vensim](https://img.shields.io/badge/Model-Vensim%20PLE-FF6F00?style=for-the-badge)](#)

> 🚀 **Simulador en Producción:** [https://matenimientopreventivo-simulacion.onrender.com/](https://matenimientopreventivo-simulacion.onrender.com/)  
> 👥 **Desarrollado por:** [Diego Aristizábal](https://github.com/diego-col-un) & [Ana María Suárez](https://github.com/anasuarezmo)  
> 🏛️ **Universidad Nacional de Colombia** — Facultad de Minas  
> 🗓️ **Fecha:** Noviembre de 2026

---

## 📌 Descripción del Proyecto

Este proyecto modela y simula la dinámica operativa de un parque tecnológico cerrado de **100 equipos de cómputo y telecomunicaciones** a lo largo de un horizonte temporal de **60 meses (5 años)**. Basado en los principios de la **Dinámica de Sistemas (Jay Forrester y John Sterman)**, el modelo analiza el balance (*trade-off*) entre la inversión periódica en **Mantenimiento Preventivo (MP)** y los costos derivados de fallas no planificadas: reparaciones por **Mantenimiento Correctivo (MC)** y pérdidas por lucro cesante (**Costo de Inactividad**).

El modelo demuestra analítica y numéricamente cómo la ausencia o retraso del mantenimiento preventivo detona un **círculo vicioso de sobrecarga y degradación acelerada** que satura la capacidad finita del taller, llevando al parque a una crisis de disponibilidad.

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                          ARQUITECTURA DEL PROYECTO                              │
├─────────────────────────┬──────────────────────────┬────────────────────────────┤
│ 📐 Modelo Forrester     │ 🐍 Suite Computacional   │ 🌐 Simulador Web en Vivo   │
│    documento.mdl        │    scripts/              │    simulador-mantenimiento │
│ • 5 Niveles acumuladores│ • Integrador Euler       │ • Interfaz interactiva     │
│ • Retardo de 1er orden  │ • Análisis de Tornado    │ • Animación paso a paso    │
│ • Paso dt = 0.25 meses  │ • Barrido de intervalo   │ • Renderizado SVG/Canvas   │
│ • 4 Políticas evaluadas │ • Reportes PDF ejecutivos│ • Conector de análisis LLM │
└─────────────────────────┴──────────────────────────┴────────────────────────────┘
```

---

## 🎯 Pregunta de Investigación e Hipótesis Dinámica

* **Pregunta Central:**  
  ¿Con qué periodicidad e intensidad conviene intervenir preventivamente un parque tecnológico para maximizar la disponibilidad de los equipos y minimizar el costo acumulado total de ciclo de vida?

* **Hipótesis Dinámica:**
  1. **Colapso por saturación:** La política correctiva pura (*Sin MP*) detona una espiral de degradación acumulada que satura el taller ($C_{\text{taller}} = 4.0\text{ equipos/mes}$), provocando un cuello de botella irreversible en el mediano plazo.
  2. **Rendimientos decrecientes:** El mantenimiento preventivo actúa como bucle estabilizador, pero con rendimientos marginales decrecientes conforme la salud del parque se aproxima a su cota superior ($1.0$).
  3. **Existencia de un compromiso óptimo:** La curva de costo total respecto al intervalo de intervención presenta una forma convexa en "U", donde existe un punto intermedio que equilibra el costo de inspección con el ahorro en emergencias e inactividad.

---

## 🔄 Estructura de Bucles de Realimentación (Feedback Loops)

El comportamiento dinámico está gobernado por tres bucles interconectados:

1. **R1 — Círculo Vicioso de Degradación (Reforzador / Bola de nieve):**  
   $$\text{Salud } \downarrow \;\longrightarrow\; \text{Tasa de Fallas } \uparrow \;\longrightarrow\; \text{Equipos en Falla } \uparrow \;\longrightarrow\; \text{Sobrecarga Operativa } \uparrow \;\longrightarrow\; \text{Degradación } \uparrow \;\longrightarrow\; \text{Salud } \downarrow$$
   *Mecanismo desestabilizador responsable del colapso del sistema en ausencia de prevención.*

2. **B1 — Compensación por Mantenimiento Preventivo (Balanceador):**  
   $$\text{Salud } \downarrow \;\longrightarrow\; \text{Brecha } (1 - \text{Salud}) \uparrow \;\longrightarrow\; \text{Recuperación por MP } \uparrow \;\longrightarrow\; \text{Salud } \uparrow$$
   *Frena el deterioro del hardware con efecto gradual modelado mediante un retardo de primer orden ($\tau = 3\text{ meses}$).*

3. **B2 — Taller de Reparación y Restricción de Capacidad (Balanceador no lineal):**  
   $$\text{Equipos en Falla } \uparrow \;\longrightarrow\; \text{Demanda de Reparación } \uparrow \;\longrightarrow\; \text{Equipos en Falla } \downarrow$$
   *Posee una capacidad máxima de $C_{\text{taller}} = 4.0\text{ equipos/mes}$. Cuando la demanda excede dicho tope ($F \ge 6\text{ equipos}$), el bucle se satura y deja de controlar el inventario de fallas.*

---

## 📐 Formulación Matemática y Ecuaciones de Balance

El sistema continuo se modela mediante el vector de estado $\vec{y}(t) = [O, F, S, C_m, C_i, MP_e]^T \in \mathbb{R}^6$:

### Ecuaciones de Nivel (Stocks / Balance)
* **Equipos Operativos ($O$):**
  $$\frac{dO(t)}{dt} = R(t) - F_{\text{flujo}}(t), \quad O(0) = 96 \text{ equipos}$$
* **Equipos en Falla ($F$):**
  $$\frac{dF(t)}{dt} = F_{\text{flujo}}(t) - R(t), \quad F(0) = 4 \text{ equipos}$$
  *(Ley de Conservación: $\frac{d(O+F)}{dt} = 0 \implies O(t) + F(t) = 100 \text{ equipos (constante)} $)*
* **Salud del Parque ($S$):**
  $$\frac{dS(t)}{dt} = \text{Rec}_{\text{MP}}(t) - \text{Deg}(t), \quad S(0) = 0.85 \quad [\text{adimensional } 0-1]$$
* **Costo Acumulado de Mantenimiento ($C_m$):**
  $$\frac{dC_m(t)}{dt} = c_{\text{mp}}(t) + c_{\text{mc}}(t), \quad C_m(0) = 0 \text{ USD}$$
* **Costo Acumulado de Inactividad ($C_i$):**
  $$\frac{dC_i(t)}{dt} = c_{\text{inact}}(t), \quad C_i(0) = 0 \text{ USD}$$
* **Nivel de Retardo de Política ($MP_e$):**
  $$\frac{d(MP_e(t))}{dt} = \frac{f_{\text{mp}} - MP_e(t)}{\tau_{\text{mp}}}, \quad MP_e(0) = 0 \text{ mes}^{-1}, \quad \tau_{\text{mp}} = 3.0 \text{ meses}$$

### Ecuaciones de Flujo (Rates) y Parámetros
* **Fallas:** $F_{\text{flujo}}(t) = O(t) \cdot \lambda(S(t))$ con $\lambda(S) = 0.02 \cdot [1 + 4 \cdot (1 - S(t))]$ $[1/\text{mes}]$
* **Reparación:** $R(t) = \min\left( \frac{F(t)}{1.5}, \; 4.0 \right)$ $[\text{equipos/mes}]$ *(Umbral de saturación en $F = 6$ equipos)*
* **Degradación:** $\text{Deg}(t) = S(t) \cdot 0.025 \cdot \left[ 1 + 2.0 \cdot \frac{F(t)}{100} \right]$ $[1/\text{mes}]$
* **Recuperación por MP:** $\text{Rec}_{\text{MP}}(t) = (1 - S(t)) \cdot 0.6 \cdot MP_e(t)$ $[1/\text{mes}]$
* **Ecuaciones de Costos:**
  * Preventivo: $c_{\text{mp}}(t) = f_{\text{mp}} \cdot O(t) \cdot 120 \text{ USD/mes}$
  * Correctivo: $c_{\text{mc}}(t) = R(t) \cdot 900 \text{ USD/mes}$
  * Inactividad: $c_{\text{inact}}(t) = F(t) \cdot 600 \text{ USD/mes}$

---

## 📊 Comparación de Políticas y Resultados Clave

Simulación numérica ejecutada sobre un horizonte de **60 meses** con paso de integración de Euler $\Delta t = 0.25$ meses:

| Escenario de Política | Intervalo | Salud Final | Disponibilidad Media | Inactividad Media | Costo Total (60 m) | Diagnóstico Dinámico |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **1. Sin MP** | $0\text{ m}$ | $0.081$ | $71.96\%$ | $28.04\%$ | **USD 1,217,552** | Taller colapsado (saturado $52.25$ meses). |
| **2. MP baja** | $12\text{ m}$ | $0.606$ | $89.32\%$ | $10.68\%$ | **USD 647,761** | Prevención insuficiente; saturado $47.75$ meses. |
| **3. MP intermedia** | $6\text{ m}$ | $0.783$ | $94.75\%$ | $5.25\%$ | **USD 491,989** | **Política más eficiente:** Menor costo total sin saturación. |
| **4. MP intensiva** | $3\text{ m}$ | $0.881$ | $95.65\%$ | $4.35\%$ | **USD 542,521** | Máxima disponibilidad con sobrecosto por intervenciones. |

> 💡 **Conclusión del caso base:**  
> La política **semestral (cada 6 meses)** logra un ahorro del **$59.59\%$** frente a la estrategia reactiva sin mantenimiento, garantizando que el taller opere siempre dentro de su rango de fluidez ($R < 4.0$). En el barrido continuo de parámetros, el mínimo analítico del intervalo se ubica en **$6.5\text{ meses}$**.

---

## 🌐 Simulador Web y Despliegue

La solución cuenta con un simulador interactivo desarrollado en JavaScript Vanilla (HTML5 Canvas y SVG) que corre de forma autónoma en el navegador:

* **Demo en Vivo (Nube):**  
  👉 **[https://matenimientopreventivo-simulacion.onrender.com/](https://matenimientopreventivo-simulacion.onrender.com/)**
* **Ejecución Local:**  
  1. Navega a `simulador-mantenimiento/simulador-mantenimiento/`.
  2. Abre `index.html` en cualquier navegador web moderno (no requiere servidor local ni dependencias Node.js).
  3. Modifica parámetros de capacidad, costos y tiempos en tiempo real para evaluar la respuesta dinámica inmediata.

---

## 🚀 Entorno de Simulación y Validación en Python

### 1. Instalación de Dependencias
```bash
pip install -r requirements.txt
```

### 2. Flujo de Reproducción Numérica
```bash
# 1. Simulación base por consola y visualización numérica
python scripts/modelo_mantenimiento.py

# 2. Análisis de tornado, sensibilidad y barrido de óptimo
python scripts/analisis.py

# 3. Generación programática de diagramas (Causal y Forrester)
python scripts/diagramas.py

# 4. Compilación de informes técnicos y documentación en PDF
python scripts/reporte.py
python scripts/generar_pdf_formulacion.py
python scripts/generar_pdf_explicacion.py
```

### 3. Suite de Pruebas Automatizadas
Para verificar la convergencia del integrador Euler, la ley de conservación del parque y la paridad entre implementaciones (Python vs. JavaScript):
```bash
python -B -m unittest discover -s sustentacion -p 'test_*.py' -v
```

---

## 📁 Estructura del Repositorio

```text
dinamicaSistemas-MantenimientoPreventivo/
├── documento.mdl                    # Modelo canónico de Forrester en Vensim (UTF-8)
├── reporte_analisis.pdf             # Reporte ejecutivo global del análisis y conclusiones
├── README.md                        # Documentación principal del repositorio
│
├── diagramas/                       # Diagramas causales, Forrester y gráficos de resultados
│   ├── diagrama_causal.png          # Estructura de bucles de realimentación (R1, B1, B2)
│   ├── diagrama_forrester.png       # Diagrama de niveles y flujos
│   ├── resultados_trayectorias.png  # Trayectorias temporales de salud y disponibilidad
│   ├── resultados_costos.png        # Desglose de costos acumulados por escenario
│   ├── resultados_sensibilidad.png  # Diagrama de tornado de variables críticas
│   └── resultados_intervalo_optimo.png # Curva de barrido del intervalo de MP
│
├── formulacionMatematica/           # Deducción analítica formal y análisis de estabilidad
│   ├── Formulacion_Matematica_Dinamica_Sistemas.pdf
│   ├── Explicacion_Detallada_Formulacion_Matematica.pdf
│   ├── README.md
│   └── EXPLICACION_FORMULACION.md
│
├── sustentacion/                    # Material de soporte para sustentación oral y rúbrica
│   ├── GUIA_SUSTENTACION.md         # Guion paso a paso y respuestas a preguntas de evaluación
│   ├── DEMOSTRACIONES.md            # Demostraciones matemáticas y análisis de equilibrio
│   └── test_verificacion.py         # Pruebas unitarias de consistencia y conservación
│
├── scripts/                         # Código fuente de simulación en Python
│   ├── modelo_mantenimiento.py      # Solucionador numérico (NumPy / Euler)
│   ├── analisis.py                  # Sensibilidad y optimización
│   ├── diagramas.py                 # Renderizado de gráficas con Matplotlib
│   └── reporte.py                   # Generación de reportes ejecutivos (ReportLab)
│
└── simulador-mantenimiento/         # Frontend interactivo desplegado en Render
    └── simulador-mantenimiento/
        ├── index.html               # Interfaz de usuario
        ├── css/styles.css           # Estilos responsivos
        └── js/                      # Motor de simulación en cliente (Euler en JS)
```

---

## 👥 Equipo de Trabajo

Proyecto desarrollado para el curso de **Dinámica de Sistemas**, **Universidad Nacional de Colombia**:

| Autor | GitHub | Rol / Contribución |
| :--- | :--- | :--- |
| **Diego Aristizábal** | [@diego-col-un](https://github.com/diego-col-un) | Modelado causal, arquitectura del simulador y análisis experimental |
| **Ana María Suárez** | [@anasuarezmo](https://github.com/anasuarezmo) | Formulación matemática, validación de equilibrios y pruebas de consistencia |

---

## 🤝 Declaración de Uso de IA y Agradecimientos

En estricto cumplimiento de los lineamientos del **IEEE** (*IEEE Author Guidelines for Artificial Intelligence (AI)-Generated Text*), se declara formalmente el uso asistido de herramientas de IA Generativa:

* **Claude (Anthropic):** Utilizado en la conceptualización de diagramas causales, refinamiento de ecuaciones en Vensim (`documento.mdl`) y arquitectura del simulador web.
* **Gemini (Google DeepMind):** Empleado en la formulación analítica de ecuaciones de balance, consistencia dimensional, selección del paso de Euler ($\Delta t \le \tau_{\min}/2$) y scripts de reporte con ReportLab.

Los autores revisaron, validaron y asumen plena responsabilidad por el contenido, las deducciones y las conclusiones presentadas.

---

## 📚 Referencias Bibliográficas

Formato estándar **IEEE**:

```text
[1] J. D. Sterman, Business Dynamics: Systems Thinking and Modeling for a Complex World. Boston, MA, USA: Irwin/McGraw-Hill, 2000.
[2] J. W. Forrester, Industrial Dynamics. Cambridge, MA, USA: The MIT Press, 1961.
[3] J. W. Forrester, Principles of Systems, 2nd ed. Cambridge, MA, USA: Wright-Allen Press, 1968.
[4] A. K. S. Jardine and A. H. C. Tsang, Maintenance, Replacement, and Reliability: Theory and Applications, 2nd ed. Boca Raton, FL, USA: CRC Press, 2013.
[5] B. S. Blanchard, D. Verma, and E. L. Peterson, Maintainability: A Key to Effective Serviceability and Maintenance Management. New York, NY, USA: John Wiley & Sons, 1995.
[6] Ventana Systems, Vensim Modeling Guide: Version 10. Harvard, MA, USA: Ventana Systems, Inc., 2023. [Online]. Available: https://vensim.com/documentation/
[7] IEEE, "IEEE Author Guidelines for Artificial Intelligence (AI)-Generated Text," IEEE Author Center, 2023. [Online]. Available: https://open.ieee.org/author-guidelines-for-artificial-intelligence-ai-generated-text/
```
