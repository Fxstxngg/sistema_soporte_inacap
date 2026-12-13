import sqlite3
from contextlib import closing
from pathlib import Path
from config.settings import DB_PATH


class DatabaseConnection:
    """Gestiona la conexión a SQLite con integridad referencial y cierre seguro."""

    def __init__(self, db_path: str = DB_PATH):
        self._db_path = db_path
        Path(self._db_path).parent.mkdir(parents=True, exist_ok=True)

    def conectar(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def ejecutar_consulta(self, query: str, params: tuple = ()) -> list[sqlite3.Row]:
        with closing(self.conectar()) as conn:
            cursor = conn.execute(query, params)
            return cursor.fetchall()

    def ejecutar_comando(self, query: str, params: tuple = ()) -> int:
        with closing(self.conectar()) as conn:
            cursor = conn.execute(query, params)
            conn.commit()
            return cursor.lastrowid
