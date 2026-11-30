"""Genera el diagrama de niveles y flujos (SVG) por sectores."""
import math

AZ = "#1f4e8c"
GR = "#555555"
out = []


def T(x, y, s, size=14, w="normal", col="#191919", anchor="middle", style="normal"):
    out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" fill="{col}" '
               f'text-anchor="{anchor}" font-style="{style}">{s}</text>')


def stock(x, y, w, h, nombre, unidad):
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="#eaf1fb" stroke="{AZ}" stroke-width="2.2"/>')
    T(x + w / 2, y + h / 2 - 3, nombre, 15, "bold", AZ)
    T(x + w / 2, y + h / 2 + 15, unidad, 11.5, col=GR)


def cloud(x, y):
    out.append(f'<g fill="#ffffff" stroke="{GR}" stroke-width="1.4">'
               f'<circle cx="{x-9}" cy="{y+2}" r="9"/><circle cx="{x+9}" cy="{y+2}" r="9"/>'
               f'<circle cx="{x}" cy="{y-6}" r="10"/></g>'
               f'<rect x="{x-12}" y="{y-2}" width="24" height="10" fill="#ffffff"/>')


def pipe(x1, y, x2, vx, nombre, sub=None, arrow=True, lab=None):
    out.append(f'<line x1="{x1}" y1="{y}" x2="{x2 - (8 if arrow else 0)}" y2="{y}" stroke="{AZ}" stroke-width="7"/>')
    out.append(f'<line x1="{x1}" y1="{y}" x2="{x2 - (8 if arrow else 0)}" y2="{y}" stroke="#ffffff" stroke-width="2.5"/>')
    if arrow:
        out.append(f'<polygon points="{x2},{y} {x2-12},{y-8} {x2-12},{y+8}" fill="{AZ}"/>')
    # válvula
    out.append(f'<polygon points="{vx-9},{y-11} {vx+9},{y-11} {vx-9},{y+11} {vx+9},{y+11}" fill="#ffffff" '
               f'stroke="{AZ}" stroke-width="2"/>')
    lx, ly, anc = lab if lab else (vx, y + 30, "middle")
    T(lx, ly, nombre, 13, "bold", anchor=anc)
    if sub:
        T(lx, ly + 15, sub, 11, col=GR, anchor=anc)


def aux(x, y, nombre, sub=None, below=False, pos=None):
    out.append(f'<circle cx="{x}" cy="{y}" r="6" fill="#ffffff" stroke="{GR}" stroke-width="1.8"/>')
    if pos == "right":
        T(x + 12, y + 5, nombre, 13, "bold", anchor="start")
        if sub:
            T(x + 12, y + 19, sub, 10.5, col=GR, anchor="start")
        return
    if pos == "left":
        T(x - 12, y + 5, nombre, 13, "bold", anchor="end")
        if sub:
            T(x - 12, y + 19, sub, 10.5, col=GR, anchor="end")
        return
    dy = 22 if below else -12
    T(x, y + dy, nombre, 13, "bold")
    if sub:
        T(x, y + dy + 14, sub, 10.5, col=GR)


def sombra(x, y, nombre):
    T(x, y + 4, f"⟨{nombre}⟩", 13, col="#777777", style="italic")


def link(x1, y1, x2, y2, curva=0.0, signo=None):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy) or 1
    cx, cy = mx - dy / L * curva, my + dx / L * curva
    out.append(f'<path d="M{x1},{y1} Q{cx:.1f},{cy:.1f} {x2},{y2}" fill="none" stroke="{GR}" '
               f'stroke-width="1.3" marker-end="url(#fl)"/>')
    if signo:
        sx, sy = 0.25 * mx + 0.75 * cx if curva else mx, 0.25 * my + 0.75 * cy if curva else my
        T(sx + 7, sy - 4, signo, 13, "bold", "#191919")


def panel(ox, oy, titulo, fn):
    out.append(f'<g transform="translate({ox},{oy})">')
    out.append('<rect x="0" y="0" width="580" height="380" rx="10" fill="#fcfcfc" stroke="#dddddd"/>')
    T(14, 26, titulo, 16, "bold", anchor="start")
    out.append('<g transform="translate(0,30)">')
    fn()
    out.append('</g></g>')


def A():
    cloud(35, 95)
    pipe(48, 95, 190, 120, "Proy", "pulsos de B₀")
    stock(190, 65, 130, 60, "Backlog B", "tareas")
    pipe(320, 95, 445, 382, "Des", None)
    stock(445, 65, 120, 60, "Completadas C", "tareas")
    cloud(35, 275)
    pipe(48, 275, 190, 120, "Gen", None, lab=(108, 256, "end"))
    stock(190, 245, 130, 60, "Deuda D", "tareas de retrabajo")
    pipe(320, 275, 445, 382, "Pago", None)
    cloud(462, 275)
    aux(500, 185, "E_D", "tabla de D/B₀", pos="right")
    link(320, 250, 493, 186, -20, "−")
    link(496, 179, 390, 108, 14, "+")
    link(498, 191, 390, 263, -10, "+")
    link(372, 106, 130, 262, 0, "+")
    aux(382, 22, "mult", "1 + g·a·M", pos="right")
    link(382, 28, 382, 82, 0, "+")
    sombra(300, 6, "a")
    sombra(300, 40, "M")
    link(314, 7, 375, 20, 0)
    link(316, 38, 375, 25, 0)
    T(470, 40, "N, p₀, f", 11.5, col=GR, anchor="start")
    link(468, 44, 392, 86, 0)
    sombra(55, 345, "a")
    sombra(125, 352, "M")
    sombra(195, 345, "r")
    link(62, 334, 115, 288, 0, "+")
    link(125, 340, 121, 290, 0, "−")
    link(188, 334, 127, 288, 0, "−")
    T(560, 350, "Flujos en tareas/semana", 11.5, col=GR, anchor="end")


def B():
    cloud(35, 95)
    pipe(48, 95, 190, 120, "Ajuste de V", "(Des − V)/τ_V")
    stock(190, 65, 130, 60, "Velocidad V", "tareas/semana")
    sombra(120, 15, "Des")
    link(120, 22, 120, 82, 0, "+")
    cloud(35, 275)
    pipe(48, 275, 190, 120, "Ajuste de K", "(K* − K)/τ_K")
    stock(190, 245, 130, 60, "Confianza K", "adim. [0, 1]")
    aux(120, 190, "K*", None)
    link(122, 197, 120, 262, 0, "+")
    link(205, 125, 128, 186, 0, "+")
    sombra(40, 196, "M")
    link(55, 192, 112, 190, 0, "+")
    aux(265, 190, "I", None, below=False)
    link(258, 190, 128, 190, 0, "−")
    sombra(360, 168, "D")
    sombra(360, 214, "r")
    link(345, 170, 272, 186, 0, "+")
    link(345, 212, 272, 194, 0, "−")
    link(195, 248, 130, 264, 12)
    aux(460, 275, "a", "a = a_max·K", below=True)
    link(320, 275, 452, 275, 0, "+")
    T(470, 210, "K₀, α, β, γ, V₀", 11.5, col=GR)
    T(470, 226, "en K*", 11.5, col=GR)


def C():
    cloud(35, 95)
    pipe(48, 95, 190, 120, "Aprendizaje", "λ(1−a)(1−U)")
    stock(190, 65, 130, 60, "Comprensión U", "adim. [0, 1]")
    pipe(320, 95, 445, 382, "Erosión", "μ·a·(1−r)·U", lab=(398, 60, "start"))
    cloud(462, 95)
    sombra(255, 8, "a")
    link(243, 12, 130, 82, 0, "−")
    link(267, 12, 374, 82, 0, "+")
    aux(382, 215, "r", "rigor de revisión", pos="left")
    link(300, 125, 376, 210, -15, "+")
    link(382, 208, 382, 108, 0, "−")
    sombra(520, 170, "K")
    link(505, 172, 389, 212, 0, "−")
    aux(470, 275, "P", "presión de plazo", pos="right")
    link(464, 273, 388, 220, 0, "−")
    sombra(420, 335, "B")
    sombra(520, 335, "capacidad")
    link(426, 324, 465, 282, 0, "+")
    link(512, 324, 473, 282, 0, "−")
    sombra(230, 290, "Gen, I")
    link(375, 222, 262, 282, 0)
    T(370, 254, "parámetros: r₀, κ, E_P", 11.5, col=GR, anchor="end")
    T(560, 30, "Flujos en 1/semana", 11.5, col=GR, anchor="end")


def L():
    T(14, 38, "Convenciones", 16, "bold", anchor="start")
    stock(20, 52, 110, 44, "Nivel", "acumula")
    T(150, 79, "Nivel (stock): se integra en el tiempo", 13, anchor="start")
    pipe(20, 130, 130, 75, "", None)
    T(150, 135, "Flujo con válvula (tasa por semana)", 13, anchor="start")
    cloud(75, 182)
    T(150, 187, "Nube: fuente o sumidero fuera de la frontera", 13, anchor="start")
    aux(75, 228, "", None)
    T(150, 233, "Auxiliar: se calcula en cada paso", 13, anchor="start")
    sombra(75, 272, "x")
    T(150, 277, "Sombra: variable definida en otro sector", 13, anchor="start")
    out.append(f'<line x1="30" y1="318" x2="120" y2="318" stroke="{GR}" stroke-width="1.3" marker-end="url(#fl)"/>')
    T(150, 323, "Enlace de información, con su polaridad", 13, anchor="start")
    T(20, 362, "V es un retardo de información de primer orden; M es exógena (curva S).", 12, col=GR, anchor="start")


def main():
    out.append('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1180 780" font-family="Helvetica, Arial, sans-serif">')
    out.append('<defs><marker id="fl" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
               f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{GR}"/></marker></defs>')
    out.append('<rect width="1180" height="780" fill="#ffffff"/>')
    panel(0, 0, "A. Producción y deuda", A)
    panel(600, 0, "B. Percepción, confianza y uso de IA", B)
    panel(0, 400, "C. Comprensión y revisión", C)
    out.append('<g transform="translate(600,400)"><rect x="0" y="0" width="580" height="380" rx="10" fill="#fcfcfc" stroke="#dddddd"/>')
    L()
    out.append('</g>')
    out.append('</svg>')
    open("diagrama_niveles_flujos.svg", "w").write("\n".join(out))


main()
