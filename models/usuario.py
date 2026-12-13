from __future__ import annotations
from config.settings import ROLES_VALIDOS
from utils.exceptions import ValidacionError


class Usuario:
    """Representa a un usuario del sistema con control de rol y estado activo."""

    def __init__(
        self,
        username: str,
        nombre: str,
        rol: str,
        password_hash: str = "",
        activo: bool = True,
        id: int | None = None,
    ) -> None:
        self._id = id
        self.username = username
        self.nombre = nombre
        self.rol = rol
        self._password_hash = password_hash
        self._activo = bool(activo)

    @property
    def id(self) -> int | None:
        return self._id

    @property
    def username(self) -> str:
        return self._username

    @username.setter
    def username(self, valor: str) -> None:
        if not valor or not valor.strip():
            raise ValidacionError("El nombre de usuario no puede estar vacío.")
        self._username = valor.strip()

    @property
    def nombre(self) -> str:
        return self._nombre

    @nombre.setter
    def nombre(self, valor: str) -> None:
        if not valor or not valor.strip():
            raise ValidacionError("El nombre completo no puede estar vacío.")
        self._nombre = valor.strip()

    @property
    def rol(self) -> str:
        return self._rol

    @rol.setter
    def rol(self, valor: str) -> None:
        if valor not in ROLES_VALIDOS:
            raise ValidacionError(f"Rol inválido '{valor}'. Permitidos: {', '.join(ROLES_VALIDOS)}.")
        self._rol = valor

    @property
    def password_hash(self) -> str:
        return self._password_hash

    @property
    def activo(self) -> bool:
        return self._activo

    @activo.setter
    def activo(self, valor: bool) -> None:
        self._activo = bool(valor)

    def es_administrador(self) -> bool:
        return self._rol == "Administrador"

    def __str__(self) -> str:
        estado = "Activo" if self._activo else "Inactivo"
        return f"[{self._id}] {self._nombre} (@{self._username}) - {self._rol} ({estado})"
