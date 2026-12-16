from __future__ import annotations
import sqlite3
from database.connection import DatabaseConnection
from models.historial_solicitud import HistorialSolicitud


class HistorialDAO:
    """Persiste y consulta la trazabilidad de cambios de estado de las solicitudes."""

    def __init__(self, db: DatabaseConnection) -> None:
        self._db = db

    def registrar(self, historial: HistorialSolicitud) -> int:
        query = """
            INSERT INTO historial_solicitudes
            (solicitud_id, usuario_id, estado_anterior, estado_nuevo, comentario, fecha_cambio)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        params = (
            historial.solicitud_id,
            historial.usuario_id,
            historial.estado_anterior,
            historial.estado_nuevo,
            historial.comentario,
            historial.fecha_cambio,
        )
        return self._db.ejecutar_comando(query, params)

    def listar_por_solicitud(self, solicitud_id: int) -> list[HistorialSolicitud]:
        query = """
            SELECT
                h.id,
                h.solicitud_id,
                h.usuario_id,
                h.estado_anterior,
                h.estado_nuevo,
                h.comentario,
                h.fecha_cambio,
                u.nombre AS usuario_nombre
            FROM historial_solicitudes h
            LEFT JOIN usuarios u ON h.usuario_id = u.id
            WHERE h.solicitud_id = ?
            ORDER BY h.id ASC
        """
        filas = self._db.ejecutar_consulta(query, (solicitud_id,))
        return [self._mapear_fila(fila) for fila in filas]

    def _mapear_fila(self, fila: sqlite3.Row) -> HistorialSolicitud:
        return HistorialSolicitud(
            id=fila["id"],
            solicitud_id=fila["solicitud_id"],
            usuario_id=fila["usuario_id"],
            estado_anterior=fila["estado_anterior"],
            estado_nuevo=fila["estado_nuevo"],
            comentario=fila["comentario"],
            fecha_cambio=fila["fecha_cambio"],
            usuario_nombre=fila["usuario_nombre"] or "",
        )