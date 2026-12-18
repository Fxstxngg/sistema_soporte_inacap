from __future__ import annotations
import sqlite3
from database.connection import DatabaseConnection
from models.usuario import Usuario
from contextlib import closing

class UsuarioDAO:
    """Gestiona las operaciones CRUD de usuarios en SQLite con consultas parametrizadas."""

    def __init__(self, db: DatabaseConnection) -> None:
        self._db = db

    def crear(self, usuario: Usuario) -> int:
        query = """
            INSERT INTO usuarios (username, password_hash, nombre, rol, activo)
            VALUES (?, ?, ?, ?, ?)
        """
        params = (
            usuario.username,
            usuario.password_hash,
            usuario.nombre,
            usuario.rol,
            1 if usuario.activo else 0,
        )
        return self._db.ejecutar_comando(query, params)

    def obtener_por_id(self, usuario_id: int) -> Usuario | None:
        query = """
            SELECT id, username, password_hash, nombre, rol, activo
            FROM usuarios
            WHERE id = ?
        """
        filas = self._db.ejecutar_consulta(query, (usuario_id,))
        return self._mapear_fila(filas[0]) if filas else None

    def obtener_por_username(self, username: str) -> Usuario | None:
        query = """
            SELECT id, username, password_hash, nombre, rol, activo
            FROM usuarios
            WHERE LOWER(username) = LOWER(?)
        """
        filas = self._db.ejecutar_consulta(query, (username,))
        return self._mapear_fila(filas[0]) if filas else None

    def listar_todos(self, solo_activos: bool = False) -> list[Usuario]:
        query = """
            SELECT id, username, password_hash, nombre, rol, activo
            FROM usuarios
        """
        if solo_activos:
            query += " WHERE activo = 1"
        query += " ORDER BY id ASC"

        filas = self._db.ejecutar_consulta(query)
        return [self._mapear_fila(fila) for fila in filas]

    def actualizar(self, usuario: Usuario) -> bool:
        query = """
            UPDATE usuarios
            SET nombre = ?, rol = ?, activo = ?
            WHERE id = ?
        """
        params = (
            usuario.nombre,
            usuario.rol,
            1 if usuario.activo else 0,
            usuario.id,
        )
        with closing(self._db.conectar()) as conn:
            cursor = conn.execute(query, params)
            conn.commit()
            return cursor.rowcount > 0

    def desactivar(self, usuario_id: int) -> bool:
        query = "UPDATE usuarios SET activo = 0 WHERE id = ?"
        with closing(self._db.conectar()) as conn:
            cursor = conn.execute(query, (usuario_id,))
            conn.commit()
            return cursor.rowcount > 0

    def _mapear_fila(self, fila: sqlite3.Row) -> Usuario:
        return Usuario(
            id=fila["id"],
            username=fila["username"],
            password_hash=fila["password_hash"],
            nombre=fila["nombre"],
            rol=fila["rol"],
            activo=bool(fila["activo"]),
        )