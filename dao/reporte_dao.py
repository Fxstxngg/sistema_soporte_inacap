from __future__ import annotations
from database.connection import DatabaseConnection


class ReporteDAO:
    """Consultas SQL parametrizadas de solo lectura para reportes de solicitudes."""

    def __init__(self, db: DatabaseConnection) -> None:
        self._db = db

    def listar_solicitudes_activas(self) -> list[dict]:
        filas = self._db.ejecutar_consulta(
            """
            SELECT s.id, s.solicitante, s.descripcion, c.nombre AS categoria,
                   s.fecha_creacion, s.prioridad, s.estado,
                   COALESCE(u.nombre, 'Sin asignar') AS responsable
            FROM solicitudes s
            INNER JOIN categorias c ON s.categoria_id = c.id
            LEFT JOIN usuarios u ON s.responsable_id = u.id
            WHERE s.activa = 1
            ORDER BY s.id ASC
            """
        )
        return [dict(fila) for fila in filas]

    def buscar_solicitud_por_id(self, solicitud_id: int) -> dict | None:
        filas = self._db.ejecutar_consulta(
            """
            SELECT s.id, s.solicitante, s.descripcion, c.nombre AS categoria,
                   s.fecha_creacion, s.prioridad, s.estado,
                   COALESCE(u.nombre, 'Sin asignar') AS responsable
            FROM solicitudes s
            INNER JOIN categorias c ON s.categoria_id = c.id
            LEFT JOIN usuarios u ON s.responsable_id = u.id
            WHERE s.id = ? AND s.activa = 1
            """,
            (solicitud_id,),
        )
        return dict(filas[0]) if filas else None

    def listar_solicitudes_pendientes(self) -> list[dict]:
        filas = self._db.ejecutar_consulta(
            """
            SELECT s.id, s.solicitante, s.descripcion, c.nombre AS categoria,
                   s.fecha_creacion, s.prioridad, s.estado,
                   COALESCE(u.nombre, 'Sin asignar') AS responsable
            FROM solicitudes s
            INNER JOIN categorias c ON s.categoria_id = c.id
            LEFT JOIN usuarios u ON s.responsable_id = u.id
            WHERE s.estado = 'Pendiente' AND s.activa = 1
            ORDER BY s.id ASC
            """
        )
        return [dict(fila) for fila in filas]

    def resumir_cantidades_por_estado(self) -> list[dict]:
        filas = self._db.ejecutar_consulta(
            """
            SELECT estado, COUNT(*) AS total
            FROM solicitudes
            WHERE activa = 1
            GROUP BY estado
            """
        )
        return [dict(fila) for fila in filas]
