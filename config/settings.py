import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DB_PATH = str(BASE_DIR / os.getenv("DB_PATH", "database/soporte_tecnico.db"))
HASH_ITERATIONS = int(os.getenv("HASH_ITERATIONS", "100000"))

ROLES_VALIDOS = ("Administrador", "Operador")
ESTADOS_VALIDOS = ("Pendiente", "En proceso", "Resuelta", "Cerrada")
PRIORIDADES_VALIDAS = ("Baja", "Media", "Alta", "Crítica")
