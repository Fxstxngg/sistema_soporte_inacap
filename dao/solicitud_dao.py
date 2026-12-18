from __future__ import annotations
import sqlite3
from database.connection import DatabaseConnection
from models.solicitud import Solicitud
from contextlib import closing


class SolicitudDAO:
    """Gestiona las operaciones CRUD y borrado lógico de solicitudes en SQLite."""

    def __init__(self, db: DatabaseConnection) -> None:
        self._db = db

    def crear(self, solicitud: Solicitud) -> int:
        query = """
            INSERT INTO solicitudes
            (solicitante, descripcion, categoria_id, fecha_creacion, prioridad, estado, responsable_id, activa)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """
        params = (
            solicitud.solicitante,
            solicitud.descripcion,
            solicitud.categoria_id,
            solicitud.fecha_creacion,
            solicitud.prioridad,
            solicitud.estado,
            solicitud.responsable_id,
            1 if solicitud.activa else 0,
        )
        return self._db.ejecutar_comando(query, params)

    def obtener_por_id(
        self, solicitud_id: int, incluir_canceladas: bool = False
    ) -> Solicitud | None:
        query = """
            SELECT
                s.id,
                s.solicitante,
                s.descripcion,
                s.categoria_id,
                s.fecha_creacion,
                s.prioridad,
                s.estado,
                s.responsable_id,
                s.activa,
                c.nombre AS categoria_nombre,
                u.nombre AS responsable_nombre
            FROM solicitudes s
            INNER JOIN categorias c ON s.categoria_id = c.id
            LEFT JOIN usuarios u ON s.responsable_id = u.id
            WHERE s.id = ?
        """
        if not incluir_canceladas:
            query += " AND s.activa = 1"

        filas = self._db.ejecutar_consulta(query, (solicitud_id,))
        return self._mapear_fila(filas[0]) if filas else None

    def listar_todas(self, incluir_canceladas: bool = False) -> list[Solicitud]:
        query = """
            SELECT
                s.id,
                s.solicitante,
                s.descripcion,
                s.categoria_id,
                s.fecha_creacion,
                s.prioridad,
                s.estado,
                s.responsable_id,
                s.activa,
                c.nombre AS categoria_nombre,
                u.nombre AS responsable_nombre
            FROM solicitudes s
            INNER JOIN categorias c ON s.categoria_id = c.id
            LEFT JOIN usuarios u ON s.responsable_id = u.id
        """
        if not incluir_canceladas:
            query += " WHERE s.activa = 1"
        query += " ORDER BY s.id ASC"

        filas = self._db.ejecutar_consulta(query)
        return [self._mapear_fila(fila) for fila in filas]

    def actualizar(self, solicitud: Solicitud) -> bool:
        query = """
            UPDATE solicitudes
            SET solicitante = ?,
                descripcion = ?,
                categoria_id = ?,
                prioridad = ?,
                responsable_id = ?
            WHERE id = ? AND activa = 1
        """
        params = (
            solicitud.solicitante,
            solicitud.descripcion,
            solicitud.categoria_id,
            solicitud.prioridad,
            solicitud.responsable_id,
            solicitud.id,
        )
        with closing(self._db.conectar()) as conn:
            cursor = conn.execute(query, params)
            conn.commit()
            return cursor.rowcount > 0

    def actualizar_estado(self, solicitud_id: int, nuevo_estado: str) -> bool:
        query = """
            UPDATE solicitudes
            SET estado = ?
            WHERE id = ? AND activa = 1
        """
        with closing(self._db.conectar()) as conn:
            cursor = conn.execute(query, (nuevo_estado, solicitud_id))
            conn.commit()
            return cursor.rowcount > 0

    def desactivar(self, solicitud_id: int) -> bool:
        query = "UPDATE solicitudes SET activa = 0 WHERE id = ? AND activa = 1"
        with closing(self._db.conectar()) as conn:
            cursor = conn.execute(query, (solicitud_id,))
            conn.commit()
            return cursor.rowcount > 0

    def obtener_categoria_activa(self, categoria_id: int) -> sqlite3.Row | None:
        query = "SELECT id, nombre FROM categorias WHERE id = ? AND activa = 1"
        filas = self._db.ejecutar_consulta(query, (categoria_id,))
        return filas[0] if filas else None

    def listar_categorias_activas(self) -> list[sqlite3.Row]:
        query = "SELECT id, nombre FROM categorias WHERE activa = 1 ORDER BY id ASC"
        return self._db.ejecutar_consulta(query)

    def _mapear_fila(self, fila: sqlite3.Row) -> Solicitud:
        return Solicitud(
            id=fila["id"],
            solicitante=fila["solicitante"],
            descripcion=fila["descripcion"],
            categoria_id=fila["categoria_id"],
            fecha_creacion=fila["fecha_creacion"],
            prioridad=fila["prioridad"],
            estado=fila["estado"],
            responsable_id=fila["responsable_id"],
            activa=bool(fila["activa"]),
            categoria_nombre=fila["categoria_nombre"] or "",
            responsable_nombre=fila["responsable_nombre"] or "",
        )