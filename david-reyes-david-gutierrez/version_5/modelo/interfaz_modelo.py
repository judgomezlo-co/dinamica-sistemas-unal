# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "matplotlib"]
#
# [tool.uv]
# python-preference = "only-managed"
# ///
"""Interfaz gráfica del modelo (versión 5): ajustar valores, simular y ver las gráficas.

Uso:  uv run interfaz_modelo.py
Usa las ecuaciones y figuras de modelo.py. Los cambios solo viven en la
ventana: no modifican los valores del documento ni la carpeta de figuras.
(only-managed: el Python de Homebrew no siempre incluye tkinter.)
"""
import math
import tkinter as tk
from tkinter import ttk

import matplotlib
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
from matplotlib.lines import Line2D

import modelo as m

# (clave, etiqueta, mínimo, máximo, decimales); claves "E3.f" son de un escenario
# y "ED.1" / "EP.1" son puntos de las tablas
GRUPOS = [
    ("Equipo y proyecto", [
        ("N", "N · personas", 1, 30, 0),
        ("p0", "p0 · tareas/persona/semana", 0.5, 5, 2),
        ("f", "f · fracción a refactorizar", 0, 0.5, 2),
        ("B0", "B0 · tareas por proyecto", 20, 1000, 0),
        ("D0", "D0 · deuda inicial", 0, 200, 1),
        ("U0", "U(0) · comprensión inicial", 0, 1, 2),
    ]),
    ("IA y capacidad del modelo", [
        ("K0", "K(0) · confianza inicial", 0, 1, 2),
        ("a_max", "a_max · uso máximo de IA", 0, 1, 2),
        ("g", "g · ganancia de velocidad", -0.86, 4, 2),
        ("M0", "M(0) · capacidad inicial", 0.05, 0.95, 2),
        ("M48", "M(48) · capacidad semana 48", 0.05, 0.95, 2),
        ("M_inf", "M∞ · asíntota", 0.1, 1, 2),
    ]),
    ("Deuda y revisión", [
        ("delta_h", "δh · deuda por tarea manual", 0, 1, 3),
        ("delta_ia", "δIA · deuda por tarea con IA", 0, 2, 3),
        ("r0", "r0 · eficacia de la revisión", 0, 1, 2),
        ("kappa", "κ · confianza reduce revisión", 0, 1, 2),
        ("eta", "η · incidentes por deuda", 0, 0.05, 4),
    ]),
    ("Confianza y comprensión", [
        ("tauK", "τK · ajuste de K (semanas)", 1, 52, 1),
        ("tauV", "τV · velocidad percibida (sem.)", 1, 26, 1),
        ("alpha", "α · efecto de la velocidad", 0, 2, 2),
        ("beta", "β · efecto de la capacidad", 0, 2, 2),
        ("gamma", "γ · efecto de los incidentes", 0, 4, 2),
        ("lam", "λ · ritmo de aprendizaje", 0, 0.3, 3),
        ("mu", "μ · ritmo de erosión", 0, 0.1, 3),
    ]),
    ("Políticas por escenario", [
        ("E2.r_min", "E2 · piso de revisión", 0, 1, 2),
        ("E3.f", "E3 · fracción a refactorizar", 0, 0.5, 2),
        ("E4.M_speed", "E4 · velocidad de M", 0.25, 5, 2),
        ("E5.M_speed", "E5 · velocidad de M", 0.25, 5, 2),
        ("E5.kappa", "E5 · κ", 0, 1, 2),
        ("E6.r_min", "E6 · piso de revisión", 0, 1, 2),
        ("E6.f", "E6 · fracción a refactorizar", 0, 0.5, 2),
        ("E6.M_speed", "E6 · velocidad de M", 0.25, 5, 2),
    ]),
    ("Tabla ED (productividad)", [
        (f"ED.{i}", f"ED con D/B0 = {x:g}", 0.05, 1, 2) for i, x in enumerate(m.ED_X)]),
    ("Tabla EP (revisión)", [
        (f"EP.{i}", f"EP con P = {x:g}", 0, 1, 2) for i, x in enumerate(m.EP_X)]),
]
PARAMS = {p[0]: p for _, ps in GRUPOS for p in ps}
FORMAS_ED = {"Tabla": m.ED, "Elasticidad −0,72 (He et al.)": m.ED_elast}
PESTANAS = {"01_niveles": "Niveles", "02_bucles": "Bucles", "03_escenarios": "Escenarios",
            "04_H1_forma_ED": "H1", "05_H2_herencia": "H2", "06_H3_capacidad": "H3",
            "07_H4_politicas": "H4", "08_barrido_f": "Barrido f", "09_monte_carlo": "Monte Carlo"}
COLUMNAS = [("esc", "Escenario", 190), ("p1", "Proy. 1", 70), ("p2", "Proy. 2", 70),
            ("p3", "Proy. 3", 70), ("p4", "Proy. 4", 70), ("C", "Entregadas", 85),
            ("Dp", "Deuda pico", 85), ("Df", "Deuda 104", 85), ("K", "K 104", 65),
            ("U", "U 104", 65), ("cruce", "Cruce con E0", 95)]


def destino(clave):
    """Contenedor del modelo e índice donde vive un parámetro."""
    grupo, _, campo = clave.partition(".")
    if not campo:
        return m.BASE, clave
    if grupo in ("ED", "EP"):
        return (m.ED_Y if grupo == "ED" else m.EP_Y), int(campo)
    return m.SCEN[grupo], campo


def leer_modelo():
    return {k: c[i] for k, (c, i) in ((k, destino(k)) for k in PARAMS)}


def aplicar_modelo(valores, forma):
    for k, v in valores.items():
        c, i = destino(k)
        c[i] = v
    m.BASE["ED"] = forma
    m.NOMBRES["E3"] = f"E3 Refactorización {valores['E3.f'] * 100:g} %"


def texto(v, dec=4):
    return f"{v:.{dec}f}".rstrip("0").rstrip(".") if dec else f"{v:.0f}"


class Lienzo:
    """Lo que las figuras piden a pyplot, sin su estado global."""
    Line2D = Line2D

    @staticmethod
    def subplots(filas, cols, squeeze=True, **kw):
        fig = Figure(**kw)
        return fig, fig.subplots(filas, cols, squeeze=squeeze)


def resumen(res):
    filas = []
    t = m.serie(res["E0"], "t")
    for e, rows in res.items():
        dif = m.ventaja(rows, res["E0"])
        cruce = [x for x, d in zip(t, dif) if x > 1 and d < -0.5]
        fin = rows[-1]
        filas.append([m.NOMBRES[e]]
                     + ["no cierra" if math.isnan(d) else texto(d, 2) for d in m.duraciones(rows)]
                     + [f"{fin['C']:.0f}", f"{max(r['D'] for r in rows):.1f}", f"{fin['D']:.1f}",
                        f"{fin['K']:.2f}", f"{fin['U']:.2f}",
                        "—" if e == "E0" or not cruce else f"sem. {texto(cruce[0], 2)}"])
    return filas


def simular(monte_carlo):
    """Genera (tipo, nombre, contenido) a medida que cada resultado está listo."""
    res = {e: m.run(**cfg)[0] for e, cfg in m.SCEN.items()}
    yield "tabla", "Resumen", resumen(res)
    for nombre, fn in m.FIGURAS:
        if nombre != "09_monte_carlo" or monte_carlo:
            yield "figura", nombre, fn(Lienzo, res)


class Control:
    """Fila con etiqueta, casilla y deslizador sincronizados."""

    def __init__(self, padre, fila, param, base):
        self.clave, self.nombre, self.lo, self.hi, self.dec = param
        self.base = base
        self.txt = tk.StringVar(value=texto(base))
        self.etiqueta = ttk.Label(padre, text=self.nombre)
        self.etiqueta.grid(row=2 * fila, column=0, sticky="w", pady=(6, 0))
        self.entrada = ttk.Entry(padre, textvariable=self.txt, width=8, justify="right")
        self.entrada.grid(row=2 * fila, column=1, sticky="e", pady=(6, 0))
        self.barra = ttk.Scale(padre, from_=self.lo, to=self.hi)
        self.barra.set(base)
        # el comando se conecta después: set() lo dispararía y redondearía el valor base
        self.barra.configure(command=self._desde_barra)
        self.barra.grid(row=2 * fila + 1, column=0, columnspan=2, sticky="ew")
        self.sincronizando = False
        self.txt.trace_add("write", self._desde_texto)

    def _desde_barra(self, v):
        if not self.sincronizando:
            self.sincronizando = True
            self.txt.set(texto(float(v), self.dec))
            self.sincronizando = False
            self.marcar()

    def _desde_texto(self, *_):
        if not self.sincronizando:
            v = self.valor()
            if v is not None:
                self.sincronizando = True
                self.barra.set(v)
                self.sincronizando = False
            self.marcar()

    def valor(self):
        """Número dentro del rango, o None si no es válido."""
        try:
            v = float(self.txt.get().strip().replace(",", "."))
        except ValueError:
            return None
        if not self.lo <= v <= self.hi or (self.dec == 0 and v != int(v)):
            return None
        return int(v) if self.dec == 0 else v

    def marcar(self):
        v = self.valor()
        cambio = v is None or abs(v - self.base) > 1e-9
        self.etiqueta.configure(
            text=self.nombre + (f"  (base {texto(self.base)})" if cambio else ""),
            foreground="#dc3c3d" if v is None else "#257de0" if cambio else "")

    def restaurar(self):
        self.txt.set(texto(self.base))


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Modelo V5 · Agentes de IA, deuda técnica y confianza")
        self.geometry(f"{min(1400, self.winfo_screenwidth() - 40)}x"
                      f"{min(860, self.winfo_screenheight() - 100)}")
        self.minsize(900, 560)
        matplotlib.rcParams.update(m.ESTILO)
        self.controles = {}
        self.pendientes = {}
        self.lienzos = {}
        self._panel(leer_modelo())
        self._resultados()
        self.bind("<Return>", lambda _: self.iniciar())
        self.after(100, self.iniciar)

    # ------------------------------------------------------------ construcción
    def _panel(self, base):
        panel = ttk.Frame(self, padding=8)
        panel.pack(side="left", fill="y")
        pie = ttk.Frame(panel)
        pie.pack(side="bottom", fill="x")

        marco = ttk.Frame(panel)
        marco.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(marco, width=330, highlightthickness=0,
                                background=ttk.Style().lookup("TFrame", "background") or "#ececec")
        desliza = ttk.Scrollbar(marco, command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=desliza.set)
        desliza.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        cuerpo = ttk.Frame(self.canvas)
        self.canvas.create_window(0, 0, window=cuerpo, anchor="nw", width=325)
        cuerpo.bind("<Configure>", lambda _: self.canvas.configure(
            scrollregion=self.canvas.bbox("all")))
        self.canvas.configure(yscrollincrement=20)
        for ev in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.bind_all(ev, self._rueda)
        try:
            # Tk 9 envía el trackpad en un evento aparte
            self.bind_all("<TouchpadScroll>", self._trackpad)
        except tk.TclError:
            pass

        for titulo, params in GRUPOS:
            g = ttk.LabelFrame(cuerpo, text=titulo, padding=(8, 2, 8, 8))
            g.pack(fill="x", pady=(0, 8), padx=2)
            g.columnconfigure(0, weight=1)
            for i, p in enumerate(params):
                self.controles[p[0]] = Control(g, i, p, base[p[0]])

        ttk.Label(pie, text="Forma de ED").pack(anchor="w", pady=(6, 0))
        self.forma = ttk.Combobox(pie, values=list(FORMAS_ED), state="readonly")
        self.forma.current(0)
        self.forma.pack(fill="x")
        self.mc = tk.BooleanVar(value=False)
        ttk.Checkbutton(pie, text="Incluir Monte Carlo (200 corridas, más lento)",
                        variable=self.mc).pack(anchor="w", pady=4)
        self.boton = ttk.Button(pie, text="Simular", command=self.iniciar, default="active")
        self.boton.pack(fill="x")
        ttk.Button(pie, text="Restaurar valores del documento",
                   command=self.restaurar).pack(fill="x", pady=(4, 0))
        self.estado = ttk.Label(pie, wraplength=330, justify="left")
        self.estado.pack(fill="x", pady=(6, 0))
        self.progreso = ttk.Progressbar(pie)
        self.progreso.pack(fill="x", pady=(4, 0))

    def _resultados(self):
        self.fichas = ttk.Notebook(self)
        self.fichas.pack(side="right", fill="both", expand=True, padx=(0, 8), pady=8)
        hoja = ttk.Frame(self.fichas, padding=12)
        self.fichas.add(hoja, text="Resumen")
        ttk.Label(hoja, text="Duración de cada proyecto (semanas) e indicadores en 104 semanas",
                  font=("TkDefaultFont", 14, "bold")).pack(anchor="w", pady=(0, 8))
        self.tabla = ttk.Treeview(hoja, columns=[c[0] for c in COLUMNAS], show="headings",
                                  height=len(m.SCEN))
        for clave, titulo, ancho in COLUMNAS:
            self.tabla.heading(clave, text=titulo)
            self.tabla.column(clave, width=ancho, minwidth=50,
                              anchor="w" if clave == "esc" else "e")
        self.tabla.pack(fill="x")
        ttk.Label(hoja, justify="left", wraplength=900, text=(
            "Cruce con E0: primera semana en que la entrega acumulada cae por debajo del escenario "
            "sin IA.\n\nEl panel fija los valores base; las políticas de E2 a E6 se aplican encima. "
            "Monte Carlo sortea los parámetros de la tabla 13 en sus rangos, así que para ellos "
            "no usa los valores del panel.")).pack(anchor="w", pady=12)
        self.hojas = {}
        for nombre, titulo in PESTANAS.items():
            self.hojas[nombre] = ttk.Frame(self.fichas)
            self.fichas.add(self.hojas[nombre], text=titulo)
        self._vaciar()
        self.fichas.bind("<<NotebookTabChanged>>", lambda _: self._dibujar_visible())

    def _sobre_panel(self, ev):
        w = self.winfo_containing(ev.x_root, ev.y_root)
        return w is not None and str(w).startswith(str(self.canvas))

    def _rueda(self, ev):
        if self._sobre_panel(ev):
            arriba = ev.num == 4 or ev.delta > 0
            self.canvas.yview_scroll(-2 if arriba else 2, "units")

    def _trackpad(self, ev):
        # delta empaqueta dx y dy en 16 bits cada uno
        dy = ev.delta & 0xFFFF
        dy = dy - 0x10000 if dy >= 0x8000 else dy
        if dy and self._sobre_panel(ev):
            alto = self.canvas.bbox("all")[3]
            self.canvas.yview_moveto(self.canvas.yview()[0] - dy / alto)

    # -------------------------------------------------------------- simulación
    def _error(self, mensaje):
        self.estado.configure(text=mensaje, foreground="#dc3c3d")

    def leer_panel(self):
        """Valores del panel, o None si hay algún error (que queda en el estado)."""
        v = {k: c.valor() for k, c in self.controles.items()}
        for k, c in self.controles.items():
            if v[k] is None:
                entero = " (entero)" if c.dec == 0 else ""
                self._error(f"{c.nombre}: escribe un número{entero} entre "
                            f"{texto(c.lo)} y {texto(c.hi)}.")
                return None
        if max(v["M0"], v["M48"]) >= v["M_inf"]:
            self._error("M(0) y M(48) deben ser menores que M∞.")
            return None
        return v

    def iniciar(self):
        if self.boton.instate(["disabled"]):
            return
        valores = self.leer_panel()
        if valores is None:
            return
        aplicar_modelo(valores, FORMAS_ED[self.forma.get()])
        mc = self.mc_activo = self.mc.get()
        self.boton.state(["disabled"])
        self._vaciar()
        self.tabla.delete(*self.tabla.get_children())
        self.progreso.configure(maximum=len(m.FIGURAS) + (1 if mc else 0), value=0)
        self.estado.configure(text="Simulando…", foreground="")
        self.after(20, self._paso, simular(mc))

    def _paso(self, pasos):
        # un resultado por vuelta del bucle de Tk; sin hilos, porque el recolector
        # podría destruir objetos de Tk fuera del hilo principal
        try:
            tipo, nombre, dato = next(pasos)
        except StopIteration:
            self.boton.state(["!disabled"])
            self.estado.configure(text="Simulación lista.", foreground="")
            return
        except Exception as e:
            self.boton.state(["!disabled"])
            self._error(f"La simulación falló: {type(e).__name__}: {e}")
            return
        self.progreso.configure(value=self.progreso["value"] + 1)
        if tipo == "tabla":
            for fila in dato:
                self.tabla.insert("", "end", values=fila)
        else:
            self.pendientes[nombre] = dato
            self._dibujar_visible()
            if nombre == m.FIGURAS[-2][0] and self.mc_activo:
                self.estado.configure(text="Corriendo Monte Carlo, espera unos segundos…")
        self.after(20, self._paso, pasos)

    def _vaciar(self):
        self.pendientes.clear()
        for fig in self.lienzos.values():
            fig.clear()
        self.lienzos.clear()
        for nombre, hoja in self.hojas.items():
            for w in hoja.winfo_children():
                w.destroy()
            aviso = ("Marca «Incluir Monte Carlo» y pulsa Simular." if nombre == "09_monte_carlo"
                     else "Simulando…")
            ttk.Label(hoja, text=aviso).place(relx=0.5, rely=0.5, anchor="center")

    def _dibujar_visible(self):
        # cada figura se dibuja al abrir su pestaña
        visible = self.fichas.select()
        for nombre, hoja in self.hojas.items():
            if str(hoja) == visible and nombre in self.pendientes:
                fig = self.pendientes.pop(nombre)
                for w in hoja.winfo_children():
                    w.destroy()
                lienzo = FigureCanvasTkAgg(fig, master=hoja)
                barra = NavigationToolbar2Tk(lienzo, hoja, pack_toolbar=False)
                barra.pack(side="bottom", fill="x")
                lienzo.get_tk_widget().pack(fill="both", expand=True)
                lienzo.draw_idle()
                self.lienzos[nombre] = fig

    def restaurar(self):
        for c in self.controles.values():
            c.restaurar()
        self.forma.current(0)
        self.estado.configure(text="Valores restaurados. Pulsa Simular para actualizar.",
                              foreground="")


if __name__ == "__main__":
    App().mainloop()
