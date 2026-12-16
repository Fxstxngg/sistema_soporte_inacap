from __future__ import annotations
from config.settings import ESTADOS_VALIDOS, PRIORIDADES_VALIDAS
from utils.exceptions import ValidacionError


class Solicitud:
    """Representa una solicitud de soporte técnico con encapsulamiento y validaciones."""

    def __init__(
        self,
        solicitante: str,
        descripcion: str,
        categoria_id: int,
        fecha_creacion: str,
        prioridad: str,
        estado: str = "Pendiente",
        responsable_id: int | None = None,
        activa: bool = True,
        id: int | None = None,
        categoria_nombre: str = "",
        responsable_nombre: str = "",
    ) -> None:
        self._id = id
        self.solicitante = solicitante
        self.descripcion = descripcion
        self.categoria_id = categoria_id
        self._fecha_creacion = fecha_creacion
        self.prioridad = prioridad
        self.estado = estado
        self.responsable_id = responsable_id
        self._activa = bool(activa)
        self.categoria_nombre = categoria_nombre
        self.responsable_nombre = responsable_nombre

    @property
    def id(self) -> int | None:
        return self._id

    @property
    def solicitante(self) -> str:
        return self._solicitante

    @solicitante.setter
    def solicitante(self, valor: str) -> None:
        if not valor or not valor.strip():
            raise ValidacionError("El solicitante no puede estar vacío.")
        self._solicitante = valor.strip()

    @property
    def descripcion(self) -> str:
        return self._descripcion

    @descripcion.setter
    def descripcion(self, valor: str) -> None:
        if not valor or not valor.strip():
            raise ValidacionError("La descripción no puede estar vacía.")
        self._descripcion = valor.strip()

    @property
    def categoria_id(self) -> int:
        return self._categoria_id

    @categoria_id.setter
    def categoria_id(self, valor: int) -> None:
        if not isinstance(valor, int) or valor <= 0:
            raise ValidacionError("La categoría asociada debe ser un ID válido.")
        self._categoria_id = valor

    @property
    def fecha_creacion(self) -> str:
        return self._fecha_creacion

    @property
    def prioridad(self) -> str:
        return self._prioridad

    @prioridad.setter
    def prioridad(self, valor: str) -> None:
        if valor not in PRIORIDADES_VALIDAS:
            raise ValidacionError(
                f"Prioridad inválida '{valor}'. Permitidas: {', '.join(PRIORIDADES_VALIDAS)}."
            )
        self._prioridad = valor

    @property
    def estado(self) -> str:
        return self._estado

    @estado.setter
    def estado(self, valor: str) -> None:
        if valor not in ESTADOS_VALIDOS:
            raise ValidacionError(
                f"Estado inválido '{valor}'. Permitidos: {', '.join(ESTADOS_VALIDOS)}."
            )
        self._estado = valor

    @property
    def responsable_id(self) -> int | None:
        return self._responsable_id

    @responsable_id.setter
    def responsable_id(self, valor: int | None) -> None:
        if valor is not None and (not isinstance(valor, int) or valor <= 0):
            raise ValidacionError("El responsable debe ser un ID de usuario válido.")
        self._responsable_id = valor

    @property
    def activa(self) -> bool:
        return self._activa

    @activa.setter
    def activa(self, valor: bool) -> None:
        self._activa = bool(valor)

    def __str__(self) -> str:
        cat = self.categoria_nombre or f"Cat#{self._categoria_id}"
        resp = self.responsable_nombre or (
            f"User#{self._responsable_id}" if self._responsable_id else "Sin asignar"
        )
        vigencia = "Vigente" if self._activa else "Cancelada"
        return (
            f"[#{self._id}] {self._solicitante} | {cat} | Prio: {self._prioridad} | "
            f"Estado: {self._estado} ({vigencia}) | Resp: {resp} | Fecha: {self._fecha_creacion}\n"
            f"      Detalle: {self._descripcion}"
        )