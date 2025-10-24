
import re
from datetime import datetime

RE_FECHA = re.compile(r'(\b\d{2}/\d{2}/\d{4}\b)')
RE_FECHA_HORA = re.compile(r'(\b\d{2}/\d{2}/\d{4}\s+\d{2}:\d{2}\b)')
RE_NIT = re.compile(r'^\d+-[0-9K]$')

def extraer_fecha(cadena: str):
    if not cadena:
        return None
    m = RE_FECHA.search(cadena)
    if not m:
        return None
    fecha = m.group(1)
    try:
        datetime.strptime(fecha, "%d/%m/%Y")
        return fecha
    except ValueError:
        return None

def extraer_fecha_hora(cadena: str):
    if not cadena:
        return None
    m = RE_FECHA_HORA.search(cadena)
    if not m:
        return None
    fh = m.group(1)
    try:
        datetime.strptime(fh, "%d/%m/%Y %H:%M")
        return fh
    except ValueError:
        return None

def nit_valido(nit: str):
    if not nit:
        return False
    return RE_NIT.match(nit) is not None
