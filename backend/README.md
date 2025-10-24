
# Backend Flask — Servicio 2 (API)

Framework: **Flask**. Persiste en **XML** (`db/`). Implementa endpoints: configuración, consumos, inicializar, consultas, creación de datos, cancelación de instancias, facturación y consulta de facturas.

## Ejecutar
```bash
cd backend_flask
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export FLASK_APP=app.main:app
flask run
```
