from __future__ import annotations


class HistorialSolicitud:
    """Registra cada evento de trazabilidad y cambio de estado de una solicitud."""

    def __init__(
        self,
        solicitud_id: int,
        usuario_id: int,
        estado_anterior: str | None,
        estado_nuevo: str,
        comentario: str,
        fecha_cambio: str,
        id: int | None = None,
        usuario_nombre: str = "",
    ) -> None:
        self._id = id
        self._solicitud_id = solicitud_id
        self._usuario_id = usuario_id
        self._estado_anterior = estado_anterior
        self._estado_nuevo = estado_nuevo
        self._comentario = comentario
        self._fecha_cambio = fecha_cambio
        self.usuario_nombre = usuario_nombre

    @property
    def id(self) -> int | None:
        return self._id

    @property
    def solicitud_id(self) -> int:
        return self._solicitud_id

    @property
    def usuario_id(self) -> int:
        return self._usuario_id

    @property
    def estado_anterior(self) -> str | None:
        return self._estado_anterior

    @property
    def estado_nuevo(self) -> str:
        return self._estado_nuevo

    @property
    def comentario(self) -> str:
        return self._comentario

    @property
    def fecha_cambio(self) -> str:
        return self._fecha_cambio

    def __str__(self) -> str:
        origen = self._estado_anterior if self._estado_anterior else "INICIO"
        autor = self.usuario_nombre or f"Usuario#{self._usuario_id}"
        return (
            f"  [{self._fecha_cambio}] {origen} -> {self._estado_nuevo} "
            f"| Por: {autor} | Motivo: {self._comentario}"
        )