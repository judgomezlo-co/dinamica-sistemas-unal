import os
import sqlite3
import requests
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, session

load_dotenv()

app = Flask(__name__)
app.secret_key = "vitamayor_secret_key_2026"
DATABASE = "vitamayor.db"
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")


TEXTS = {
    "es": {
        "app_name": "VitaMayor",
        "hero_title": "Seguimiento integral para personas mayores",
        "hero_subtitle": "Plataforma web para apoyar a cuidadores y familias en el seguimiento funcional, cognitivo, emocional y de movilidad cotidiana.",
        "enter": "Ingresar",
        "back_home": "Volver al inicio",
        "back_menu": "Volver al menú",
        "main_panel": "Panel principal de seguimiento",
        "what_do_you_want": "¿Qué deseas hacer?",
        "menu_subtitle": "Selecciona una opción para comenzar a construir la herramienta de evaluación y seguimiento.",
        "register_person": "Registrar persona",
        "register_person_desc": "Crear el perfil básico de la persona mayor para iniciar el seguimiento.",
        "functional_eval": "Evaluación funcional",
        "functional_desc": "Registrar pruebas relacionadas con movilidad, equilibrio y autonomía.",
        "cognitive_eval": "Evaluación cognitiva",
        "cognitive_desc": "Aplicar ejercicios breves de orientación, memoria y atención.",
        "emotional_eval": "Estado emocional",
        "emotional_desc": "Explorar bienestar emocional y señales tempranas de alerta.",
        "mobility_eval": "Movilidad cotidiana",
        "mobility_desc": "Analizar el espacio vital y el nivel de desplazamiento habitual.",
        "history_graphs": "Historial y gráficas",
        "history_graphs_desc": "Visualizar resultados previos para hacer seguimiento longitudinal.",
        "ai_analysis": "Análisis con IA",
        "ai_analysis_desc": "Generar una interpretación automática de los resultados más recientes.",
        "open": "Abrir",
        "registered_people": "Personas registradas",
        "registered_people_desc": "Consulta y administra los perfiles creados en la plataforma.",
        "new_person": "Nueva persona",
        "no_people_registered": "Aún no hay personas registradas",
        "create_first_profile": "Crea el primer perfil para comenzar el seguimiento.",
        "register_now": "Registrar ahora",
        "full_name": "Nombre completo",
        "age": "Edad",
        "gender": "Género",
        "caregiver_name": "Nombre del cuidador",
        "caregiver_contact": "Contacto del cuidador",
        "initial_notes": "Observaciones iniciales",
        "save_record": "Guardar registro",
        "female": "Femenino",
        "male": "Masculino",
        "other": "Otro",
        "prefer_not_say": "Prefiere no decirlo",
        "select_option": "Selecciona una opción",
        "language": "Idioma",
        "spanish": "Español",
        "english": "Inglés",
        "history_title": "Historial y seguimiento",
        "history_subtitle": "Selecciona una persona para consultar su evolución.",
        "view_history": "Ver historial",
        "view_graphs": "Ver gráficas",
        "id_label": "ID",
        "register_older_person": "Registrar persona mayor",
        "register_older_person_desc": "Ingresa la información básica para iniciar el seguimiento."
    },
    "en": {
        "app_name": "VitaMayor",
        "hero_title": "Comprehensive monitoring for older adults",
        "hero_subtitle": "Web platform to support caregivers and families in functional, cognitive, emotional, and daily mobility follow-up.",
        "enter": "Enter",
        "back_home": "Back to home",
        "back_menu": "Back to menu",
        "main_panel": "Main follow-up panel",
        "what_do_you_want": "What would you like to do?",
        "menu_subtitle": "Select an option to start building the assessment and follow-up tool.",
        "register_person": "Register person",
        "register_person_desc": "Create the basic profile of the older adult to begin follow-up.",
        "functional_eval": "Functional assessment",
        "functional_desc": "Record tests related to mobility, balance, and autonomy.",
        "cognitive_eval": "Cognitive assessment",
        "cognitive_desc": "Apply brief orientation, memory, and attention exercises.",
        "emotional_eval": "Emotional state",
        "emotional_desc": "Explore emotional well-being and early warning signs.",
        "mobility_eval": "Daily mobility",
        "mobility_desc": "Analyze life-space mobility and usual movement range.",
        "history_graphs": "History and charts",
        "history_graphs_desc": "View previous results for longitudinal follow-up.",
        "ai_analysis": "AI analysis",
        "ai_analysis_desc": "Generate an automatic interpretation of the latest results.",
        "open": "Open",
        "registered_people": "Registered people",
        "registered_people_desc": "Review and manage profiles created in the platform.",
        "new_person": "New person",
        "no_people_registered": "There are no registered people yet",
        "create_first_profile": "Create the first profile to begin follow-up.",
        "register_now": "Register now",
        "full_name": "Full name",
        "age": "Age",
        "gender": "Gender",
        "caregiver_name": "Caregiver name",
        "caregiver_contact": "Caregiver contact",
        "initial_notes": "Initial notes",
        "save_record": "Save record",
        "female": "Female",
        "male": "Male",
        "other": "Other",
        "prefer_not_say": "Prefer not to say",
        "select_option": "Select an option",
        "language": "Language",
        "spanish": "Spanish",
        "english": "English",
        "history_title": "History and follow-up",
        "history_subtitle": "Select a person to review their progress.",
        "view_history": "View history",
        "view_graphs": "View charts",
        "id_label": "ID",
        "register_older_person": "Register older adult",
        "register_older_person_desc": "Enter the basic information to begin follow-up."
    }
}


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def get_lang():
    return session.get("lang", "es")


def tr(key):
    lang = get_lang()
    return TEXTS.get(lang, TEXTS["es"]).get(key, key)


@app.context_processor
def inject_translator():
    return {"t": tr, "current_lang": get_lang()}


def init_db():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS personas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            edad INTEGER NOT NULL,
            genero TEXT NOT NULL,
            cuidador TEXT,
            contacto TEXT,
            observaciones TEXT
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS evaluaciones_funcionales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            persona_id INTEGER NOT NULL,
            levantarse_silla INTEGER NOT NULL,
            caminar_casa INTEGER NOT NULL,
            bano_vestido INTEGER NOT NULL,
            subir_escalones INTEGER NOT NULL,
            caidas_recientes INTEGER NOT NULL,
            puntaje_total INTEGER NOT NULL,
            interpretacion TEXT NOT NULL,
            fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (persona_id) REFERENCES personas (id)
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS evaluaciones_cognitivas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            persona_id INTEGER NOT NULL,
            orientacion_dia INTEGER NOT NULL,
            orientacion_lugar INTEGER NOT NULL,
            memoria_palabras INTEGER NOT NULL,
            atencion_simple INTEGER NOT NULL,
            comprension_indicacion INTEGER NOT NULL,
            puntaje_total INTEGER NOT NULL,
            interpretacion TEXT NOT NULL,
            fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (persona_id) REFERENCES personas (id)
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS evaluaciones_emocionales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            persona_id INTEGER NOT NULL,
            animo_general INTEGER NOT NULL,
            interes_actividades INTEGER NOT NULL,
            energia_diaria INTEGER NOT NULL,
            nerviosismo_preocupacion INTEGER NOT NULL,
            sensacion_soledad INTEGER NOT NULL,
            puntaje_total INTEGER NOT NULL,
            interpretacion TEXT NOT NULL,
            fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (persona_id) REFERENCES personas (id)
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS evaluaciones_movilidad (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            persona_id INTEGER NOT NULL,
            movilidad_habitacion INTEGER NOT NULL,
            movilidad_casa INTEGER NOT NULL,
            salida_casa INTEGER NOT NULL,
            movilidad_barrio INTEGER NOT NULL,
            movilidad_fuera_barrio INTEGER NOT NULL,
            puntaje_total INTEGER NOT NULL,
            interpretacion TEXT NOT NULL,
            fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (persona_id) REFERENCES personas (id)
        )
    """)

    conn.commit()
    conn.close()


def obtener_ultimo_resultado(conn, tabla, persona_id):
    return conn.execute(
        f"SELECT fecha, puntaje_total, interpretacion FROM {tabla} WHERE persona_id = ? ORDER BY fecha DESC, id DESC LIMIT 1",
        (persona_id,)
    ).fetchone()


def generar_analisis_ia(persona, funcional, cognitivo, emocional, movilidad):
    if not OPENROUTER_API_KEY:
        return "No se encontró la API key. Configura OPENROUTER_API_KEY en el archivo .env."

    prompt = f"""
Eres un asistente de apoyo para cuidadores de adultos mayores.
No emitas diagnósticos médicos.
Redacta una interpretación clara, humana y breve en español.
Incluye:
1. resumen general,
2. posibles señales a observar,
3. sugerencia de seguimiento,
4. aclaración de que no reemplaza valoración profesional.

Datos de la persona:
Nombre: {persona['nombre']}
Edad: {persona['edad']}
Género: {persona['genero']}

Resultados más recientes:
Funcional: {funcional['puntaje_total'] if funcional else 'Sin dato'} / 10. Interpretación: {funcional['interpretacion'] if funcional else 'Sin dato'}
Cognitivo: {cognitivo['puntaje_total'] if cognitivo else 'Sin dato'} / 10. Interpretación: {cognitivo['interpretacion'] if cognitivo else 'Sin dato'}
Emocional: {emocional['puntaje_total'] if emocional else 'Sin dato'} / 10. Interpretación: {emocional['interpretacion'] if emocional else 'Sin dato'}
Movilidad: {movilidad['puntaje_total'] if movilidad else 'Sin dato'} / 10. Interpretación: {movilidad['interpretacion'] if movilidad else 'Sin dato'}
"""

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "openai/gpt-4o-mini",
        "messages": [
            {"role": "system", "content": "Eres un asistente claro, prudente y orientado al seguimiento no clínico de adultos mayores."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.4
    }

    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json=payload,
            timeout=60
        )
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]
    except Exception as e:
        return f"No fue posible generar el análisis con IA. Detalle: {str(e)}"


@app.route("/set-language/<lang>")
def set_language(lang):
    if lang in ["es", "en"]:
        session["lang"] = lang
    return redirect(request.referrer or url_for("inicio"))


@app.route("/")
def inicio():
    return render_template("index.html")


@app.route("/menu")
def menu():
    return render_template("menu.html")


@app.route("/personas")
def personas():
    conn = get_db_connection()
    personas_db = conn.execute("SELECT * FROM personas ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("personas.html", personas=personas_db)


@app.route("/personas/nuevo", methods=["GET", "POST"])
def nueva_persona():
    if request.method == "POST":
        nombre = request.form["nombre"]
        edad = request.form["edad"]
        genero = request.form["genero"]
        cuidador = request.form["cuidador"]
        contacto = request.form["contacto"]
        observaciones = request.form["observaciones"]

        conn = get_db_connection()
        conn.execute("""
            INSERT INTO personas (nombre, edad, genero, cuidador, contacto, observaciones)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (nombre, edad, genero, cuidador, contacto, observaciones))
        conn.commit()
        conn.close()

        return redirect(url_for("personas"))

    return render_template("nueva_persona.html")


@app.route("/funcional")
def funcional():
    conn = get_db_connection()
    personas_db = conn.execute("SELECT id, nombre FROM personas ORDER BY nombre ASC").fetchall()
    conn.close()
    return render_template("funcional.html", personas=personas_db)


@app.route("/funcional/guardar", methods=["POST"])
def guardar_funcional():
    persona_id = request.form["persona_id"]
    levantarse_silla = int(request.form["levantarse_silla"])
    caminar_casa = int(request.form["caminar_casa"])
    bano_vestido = int(request.form["bano_vestido"])
    subir_escalones = int(request.form["subir_escalones"])
    caidas_recientes = int(request.form["caidas_recientes"])

    puntaje_total = levantarse_silla + caminar_casa + bano_vestido + subir_escalones + caidas_recientes

    if puntaje_total >= 8:
        interpretacion = "Buen nivel funcional actual."
    elif puntaje_total >= 5:
        interpretacion = "Se observan algunas dificultades funcionales leves o moderadas."
    else:
        interpretacion = "Se recomienda atención prioritaria por posible limitación funcional importante."

    conn = get_db_connection()
    conn.execute("""
        INSERT INTO evaluaciones_funcionales (
            persona_id, levantarse_silla, caminar_casa, bano_vestido,
            subir_escalones, caidas_recientes, puntaje_total, interpretacion
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        persona_id, levantarse_silla, caminar_casa, bano_vestido,
        subir_escalones, caidas_recientes, puntaje_total, interpretacion
    ))
    conn.commit()
    conn.close()

    return redirect(url_for("resultado_funcional", persona_id=persona_id))


@app.route("/funcional/resultado/<int:persona_id>")
def resultado_funcional(persona_id):
    conn = get_db_connection()
    persona = conn.execute("SELECT * FROM personas WHERE id = ?", (persona_id,)).fetchone()
    resultado = conn.execute("""
        SELECT * FROM evaluaciones_funcionales
        WHERE persona_id = ?
        ORDER BY fecha DESC, id DESC
        LIMIT 1
    """, (persona_id,)).fetchone()
    conn.close()
    return render_template("resultado_funcional.html", persona=persona, resultado=resultado)


@app.route("/cognitivo")
def cognitivo():
    conn = get_db_connection()
    personas_db = conn.execute("SELECT id, nombre FROM personas ORDER BY nombre ASC").fetchall()
    conn.close()
    return render_template("cognitivo.html", personas=personas_db)


@app.route("/cognitivo/guardar", methods=["POST"])
def guardar_cognitivo():
    persona_id = request.form["persona_id"]
    orientacion_dia = int(request.form["orientacion_dia"])
    orientacion_lugar = int(request.form["orientacion_lugar"])
    memoria_palabras = int(request.form["memoria_palabras"])
    atencion_simple = int(request.form["atencion_simple"])
    comprension_indicacion = int(request.form["comprension_indicacion"])

    puntaje_total = orientacion_dia + orientacion_lugar + memoria_palabras + atencion_simple + comprension_indicacion

    if puntaje_total >= 8:
        interpretacion = "Rendimiento cognitivo breve dentro de lo esperado."
    elif puntaje_total >= 5:
        interpretacion = "Se observan algunas dificultades cognitivas leves."
    else:
        interpretacion = "Se recomienda ampliar la valoración por posibles alteraciones cognitivas relevantes."

    conn = get_db_connection()
    conn.execute("""
        INSERT INTO evaluaciones_cognitivas (
            persona_id, orientacion_dia, orientacion_lugar, memoria_palabras,
            atencion_simple, comprension_indicacion, puntaje_total, interpretacion
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        persona_id, orientacion_dia, orientacion_lugar, memoria_palabras,
        atencion_simple, comprension_indicacion, puntaje_total, interpretacion
    ))
    conn.commit()
    conn.close()

    return redirect(url_for("resultado_cognitivo", persona_id=persona_id))


@app.route("/cognitivo/resultado/<int:persona_id>")
def resultado_cognitivo(persona_id):
    conn = get_db_connection()
    persona = conn.execute("SELECT * FROM personas WHERE id = ?", (persona_id,)).fetchone()
    resultado = conn.execute("""
        SELECT * FROM evaluaciones_cognitivas
        WHERE persona_id = ?
        ORDER BY fecha DESC, id DESC
        LIMIT 1
    """, (persona_id,)).fetchone()
    conn.close()
    return render_template("resultado_cognitivo.html", persona=persona, resultado=resultado)


@app.route("/emocional")
def emocional():
    conn = get_db_connection()
    personas_db = conn.execute("SELECT id, nombre FROM personas ORDER BY nombre ASC").fetchall()
    conn.close()
    return render_template("emocional.html", personas=personas_db)


@app.route("/emocional/guardar", methods=["POST"])
def guardar_emocional():
    persona_id = request.form["persona_id"]
    animo_general = int(request.form["animo_general"])
    interes_actividades = int(request.form["interes_actividades"])
    energia_diaria = int(request.form["energia_diaria"])
    nerviosismo_preocupacion = int(request.form["nerviosismo_preocupacion"])
    sensacion_soledad = int(request.form["sensacion_soledad"])

    puntaje_total = animo_general + interes_actividades + energia_diaria + nerviosismo_preocupacion + sensacion_soledad

    if puntaje_total >= 8:
        interpretacion = "Estado emocional general favorable."
    elif puntaje_total >= 5:
        interpretacion = "Se observan algunas señales emocionales que conviene seguir de cerca."
    else:
        interpretacion = "Se recomienda mayor atención por posibles señales emocionales de alerta."

    conn = get_db_connection()
    conn.execute("""
        INSERT INTO evaluaciones_emocionales (
            persona_id, animo_general, interes_actividades, energia_diaria,
            nerviosismo_preocupacion, sensacion_soledad, puntaje_total, interpretacion
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        persona_id, animo_general, interes_actividades, energia_diaria,
        nerviosismo_preocupacion, sensacion_soledad, puntaje_total, interpretacion
    ))
    conn.commit()
    conn.close()

    return redirect(url_for("resultado_emocional", persona_id=persona_id))


@app.route("/emocional/resultado/<int:persona_id>")
def resultado_emocional(persona_id):
    conn = get_db_connection()
    persona = conn.execute("SELECT * FROM personas WHERE id = ?", (persona_id,)).fetchone()
    resultado = conn.execute("""
        SELECT * FROM evaluaciones_emocionales
        WHERE persona_id = ?
        ORDER BY fecha DESC, id DESC
        LIMIT 1
    """, (persona_id,)).fetchone()
    conn.close()
    return render_template("resultado_emocional.html", persona=persona, resultado=resultado)


@app.route("/movilidad")
def movilidad():
    conn = get_db_connection()
    personas_db = conn.execute("SELECT id, nombre FROM personas ORDER BY nombre ASC").fetchall()
    conn.close()
    return render_template("movilidad.html", personas=personas_db)


@app.route("/movilidad/guardar", methods=["POST"])
def guardar_movilidad():
    persona_id = request.form["persona_id"]
    movilidad_habitacion = int(request.form["movilidad_habitacion"])
    movilidad_casa = int(request.form["movilidad_casa"])
    salida_casa = int(request.form["salida_casa"])
    movilidad_barrio = int(request.form["movilidad_barrio"])
    movilidad_fuera_barrio = int(request.form["movilidad_fuera_barrio"])

    puntaje_total = movilidad_habitacion + movilidad_casa + salida_casa + movilidad_barrio + movilidad_fuera_barrio

    if puntaje_total >= 8:
        interpretacion = "Buen nivel de movilidad cotidiana y espacio vital amplio."
    elif puntaje_total >= 5:
        interpretacion = "Espacio vital moderado, conviene hacer seguimiento."
    else:
        interpretacion = "Espacio vital reducido, posible aislamiento o limitación importante."

    conn = get_db_connection()
    conn.execute("""
        INSERT INTO evaluaciones_movilidad (
            persona_id, movilidad_habitacion, movilidad_casa, salida_casa,
            movilidad_barrio, movilidad_fuera_barrio, puntaje_total, interpretacion
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        persona_id, movilidad_habitacion, movilidad_casa, salida_casa,
        movilidad_barrio, movilidad_fuera_barrio, puntaje_total, interpretacion
    ))
    conn.commit()
    conn.close()

    return redirect(url_for("resultado_movilidad", persona_id=persona_id))


@app.route("/movilidad/resultado/<int:persona_id>")
def resultado_movilidad(persona_id):
    conn = get_db_connection()
    persona = conn.execute("SELECT * FROM personas WHERE id = ?", (persona_id,)).fetchone()
    resultado = conn.execute("""
        SELECT * FROM evaluaciones_movilidad
        WHERE persona_id = ?
        ORDER BY fecha DESC, id DESC
        LIMIT 1
    """, (persona_id,)).fetchone()
    conn.close()
    return render_template("resultado_movilidad.html", persona=persona, resultado=resultado)


@app.route("/historial")
def historial():
    conn = get_db_connection()
    personas_db = conn.execute("SELECT id, nombre FROM personas ORDER BY nombre ASC").fetchall()
    conn.close()
    return render_template("historial.html", personas=personas_db)


@app.route("/historial/<int:persona_id>")
def historial_persona(persona_id):
    conn = get_db_connection()

    persona = conn.execute("SELECT * FROM personas WHERE id = ?", (persona_id,)).fetchone()

    funcionales = conn.execute("""
        SELECT fecha, puntaje_total, interpretacion
        FROM evaluaciones_funcionales
        WHERE persona_id = ?
        ORDER BY fecha DESC, id DESC
    """, (persona_id,)).fetchall()

    cognitivas = conn.execute("""
        SELECT fecha, puntaje_total, interpretacion
        FROM evaluaciones_cognitivas
        WHERE persona_id = ?
        ORDER BY fecha DESC, id DESC
    """, (persona_id,)).fetchall()

    emocionales = conn.execute("""
        SELECT fecha, puntaje_total, interpretacion
        FROM evaluaciones_emocionales
        WHERE persona_id = ?
        ORDER BY fecha DESC, id DESC
    """, (persona_id,)).fetchall()

    movilidades = conn.execute("""
        SELECT fecha, puntaje_total, interpretacion
        FROM evaluaciones_movilidad
        WHERE persona_id = ?
        ORDER BY fecha DESC, id DESC
    """, (persona_id,)).fetchall()

    conn.close()

    return render_template(
        "historial_persona.html",
        persona=persona,
        funcionales=funcionales,
        cognitivas=cognitivas,
        emocionales=emocionales,
        movilidades=movilidades
    )


@app.route("/graficas/<int:persona_id>")
def graficas_persona(persona_id):
    conn = get_db_connection()

    persona = conn.execute("SELECT * FROM personas WHERE id = ?", (persona_id,)).fetchone()

    funcionales_rows = conn.execute("""
        SELECT fecha, puntaje_total
        FROM evaluaciones_funcionales
        WHERE persona_id = ?
        ORDER BY fecha ASC, id ASC
    """, (persona_id,)).fetchall()

    cognitivas_rows = conn.execute("""
        SELECT fecha, puntaje_total
        FROM evaluaciones_cognitivas
        WHERE persona_id = ?
        ORDER BY fecha ASC, id ASC
    """, (persona_id,)).fetchall()

    emocionales_rows = conn.execute("""
        SELECT fecha, puntaje_total
        FROM evaluaciones_emocionales
        WHERE persona_id = ?
        ORDER BY fecha ASC, id ASC
    """, (persona_id,)).fetchall()

    movilidades_rows = conn.execute("""
        SELECT fecha, puntaje_total
        FROM evaluaciones_movilidad
        WHERE persona_id = ?
        ORDER BY fecha ASC, id ASC
    """, (persona_id,)).fetchall()

    conn.close()

    funcionales = [dict(row) for row in funcionales_rows]
    cognitivas = [dict(row) for row in cognitivas_rows]
    emocionales = [dict(row) for row in emocionales_rows]
    movilidades = [dict(row) for row in movilidades_rows]

    return render_template(
        "graficas.html",
        persona=persona,
        funcionales=funcionales,
        cognitivas=cognitivas,
        emocionales=emocionales,
        movilidades=movilidades
    )


@app.route("/analisis-ia")
def analisis_ia():
    conn = get_db_connection()
    personas_db = conn.execute("SELECT id, nombre FROM personas ORDER BY nombre ASC").fetchall()
    conn.close()
    return render_template("analisis_ia.html", personas=personas_db)


@app.route("/analisis-ia/<int:persona_id>")
def resultado_analisis_ia(persona_id):
    conn = get_db_connection()

    persona = conn.execute("SELECT * FROM personas WHERE id = ?", (persona_id,)).fetchone()
    funcional = obtener_ultimo_resultado(conn, "evaluaciones_funcionales", persona_id)
    cognitivo = obtener_ultimo_resultado(conn, "evaluaciones_cognitivas", persona_id)
    emocional = obtener_ultimo_resultado(conn, "evaluaciones_emocionales", persona_id)
    movilidad = obtener_ultimo_resultado(conn, "evaluaciones_movilidad", persona_id)

    conn.close()

    analisis = generar_analisis_ia(persona, funcional, cognitivo, emocional, movilidad)

    return render_template(
        "resultado_analisis_ia.html",
        persona=persona,
        funcional=funcional,
        cognitivo=cognitivo,
        emocional=emocional,
        movilidad=movilidad,
        analisis=analisis
    )


if __name__ == "__main__":
    init_db()
    app.run(debug=True) 