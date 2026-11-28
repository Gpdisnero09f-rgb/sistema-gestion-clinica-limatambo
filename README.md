# Sistema de gestión de pacientes (establecimiento de salud rural) – versión 2
Requisitos: Python 3.10+ y `pip install cryptography pytest`
- Ejecutar pruebas: `python -m pytest -q`  (82 pruebas)
- Demo: `python demo.py` · Benchmark: `python benchmark.py` · Consola: `python main.py`
- Clave de cifrado: definir variable de entorno CLINICA_KEY (clave Fernet). Sin ella se genera una temporal.
