from __future__ import annotations
from utils.exceptions import ValidacionError


class Categoria:
    """Representa una categoría de soporte técnico del sistema."""

    def __init__(
        self,
        nombre: str,
        descripcion: str,
        activa: bool = True,
        id: int | None = None,
    ) -> None:
        self._id = id
        self.nombre = nombre
        self.descripcion = descripcion
        self._activa = bool(activa)

    @property
    def id(self) -> int | None:
        return self._id

    @property
    def nombre(self) -> str:
        return self._nombre

    @nombre.setter
    def nombre(self, valor: str) -> None:
        if not valor or not valor.strip():
            raise ValidacionError("El nombre de la categoría no puede estar vacío.")
        self._nombre = valor.strip()

    @property
    def descripcion(self) -> str:
        return self._descripcion

    @descripcion.setter
    def descripcion(self, valor: str) -> None:
        if not valor or not valor.strip():
            raise ValidacionError("La descripción de la categoría no puede estar vacía.")
        self._descripcion = valor.strip()

    @property
    def activa(self) -> bool:
        return self._activa

    @activa.setter
    def activa(self, valor: bool) -> None:
        self._activa = bool(valor)

    def __str__(self) -> str:
        estado = "Activa" if self._activa else "Inactiva"
        return f"[{self._id}] {self._nombre} - {self._descripcion} ({estado})"
