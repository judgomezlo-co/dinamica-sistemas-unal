# App VitaMayor (Flask)

Aplicación web de seguimiento a personas mayores, desarrollada en la materia Sistemas Inteligentes. En este proyecto es el origen del problema modelado con Dinámica de Sistemas.

## Ejecutar
```bash
python -m venv venv
venv\Scripts\python.exe -m pip install -r requirements.txt
venv\Scripts\python.exe -m pip install requests python-dotenv
venv\Scripts\python.exe app.py
```
Abrir http://127.0.0.1:5000. Para el análisis con IA, copiar `.env.example` como `.env` y poner una clave propia.

No se incluyen `venv`, `.env` ni la base de datos `vitamayor.db` (se crea al ejecutar).
