from __future__ import annotations
from database.connection import DatabaseConnection
from models.usuario import Usuario
from utils.exceptions import AuthError, PermisoError
from utils.security import verificar_password
from utils.validators import validar_texto_no_vacio


class AuthService:
    """Gestiona autenticación, control de sesión activa y verificación de permisos."""

    def __init__(self, db: DatabaseConnection) -> None:
        self._db = db
        self._usuario_actual: Usuario | None = None

    @property
    def usuario_actual(self) -> Usuario | None:
        return self._usuario_actual

    def iniciar_sesion(self, username: str, password: str) -> Usuario:
        username_limpio = validar_texto_no_vacio(username, "usuario")
        validar_texto_no_vacio(password, "contraseña")

        filas = self._db.ejecutar_consulta(
            """
            SELECT id, username, password_hash, nombre, rol, activo
            FROM usuarios
            WHERE username = ?
            """,
            (username_limpio,),
        )

        if not filas:
            raise AuthError("Credenciales inválidas.")

        fila = filas[0]
        if not verificar_password(password, fila["password_hash"]):
            raise AuthError("Credenciales inválidas.")

        if not bool(fila["activo"]):
            raise AuthError("La cuenta de usuario está desactivada. Contacte al administrador.")

        self._usuario_actual = Usuario(
            id=fila["id"],
            username=fila["username"],
            password_hash=fila["password_hash"],
            nombre=fila["nombre"],
            rol=fila["rol"],
            activo=bool(fila["activo"]),
        )
        return self._usuario_actual

    def cerrar_sesion(self) -> None:
        self._usuario_actual = None

    def requerir_autenticacion(self) -> Usuario:
        if self._usuario_actual is None:
            raise AuthError("Debe iniciar sesión para realizar esta operación.")
        return self._usuario_actual

    def requerir_administrador(self) -> Usuario:
        usuario = self.requerir_autenticacion()
        if not usuario.es_administrador():
            raise PermisoError("Acceso denegado: esta acción requiere perfil Administrador.")
        return usuario
