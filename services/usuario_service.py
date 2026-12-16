from __future__ import annotations
from dao.usuario_dao import UsuarioDAO
from models.usuario import Usuario
from services.auth_service import AuthService
from utils.exceptions import RegistroNoEncontradoError, ValidacionError
from utils.security import hashear_password
from utils.validators import (
    validar_entero_positivo,
    validar_rol,
    validar_texto_no_vacio,
)


class UsuarioService:
    """Reglas de negocio y control de permisos para RF02 (Gestión de Usuarios)."""

    def __init__(self, usuario_dao: UsuarioDAO, auth_service: AuthService) -> None:
        self._usuario_dao = usuario_dao
        self._auth_service = auth_service

    def registrar_usuario(
        self,
        username: str,
        password_plana: str,
        nombre: str,
        rol: str,
    ) -> Usuario:
        self._auth_service.requerir_administrador()

        username_limpio = validar_texto_no_vacio(username, "usuario", min_largo=4)
        nombre_limpio = validar_texto_no_vacio(nombre, "nombre completo", min_largo=2)
        rol_limpio = validar_rol(rol.strip())

        if self._usuario_dao.obtener_por_username(username_limpio) is not None:
            raise ValidacionError(f"El nombre de usuario '{username_limpio}' ya está registrado.")

        try:
            password_hash = hashear_password(password_plana)
        except ValueError as exc:
            raise ValidacionError(str(exc)) from exc

        nuevo_usuario = Usuario(
            username=username_limpio,
            nombre=nombre_limpio,
            rol=rol_limpio,
            password_hash=password_hash,
            activo=True,
        )
        nuevo_id = self._usuario_dao.crear(nuevo_usuario)
        return Usuario(
            id=nuevo_id,
            username=nuevo_usuario.username,
            nombre=nuevo_usuario.nombre,
            rol=nuevo_usuario.rol,
            password_hash=nuevo_usuario.password_hash,
            activo=True,
        )

    def listar_usuarios(self, solo_activos: bool = False) -> list[Usuario]:
        self._auth_service.requerir_administrador()
        return self._usuario_dao.listar_todos(solo_activos=solo_activos)

    def consultar_usuario(self, usuario_id: int | str) -> Usuario:
        self._auth_service.requerir_administrador()
        id_valido = validar_entero_positivo(str(usuario_id), "ID de usuario")
        usuario = self._usuario_dao.obtener_por_id(id_valido)
        if usuario is None:
            raise RegistroNoEncontradoError(f"No existe un usuario con ID {id_valido}.")
        return usuario

    def modificar_usuario(
        self,
        usuario_id: int | str,
        nuevo_nombre: str,
        nuevo_rol: str,
    ) -> Usuario:
        admin_actual = self._auth_service.requerir_administrador()
        usuario = self.consultar_usuario(usuario_id)

        nombre_limpio = validar_texto_no_vacio(nuevo_nombre, "nombre completo", min_largo=2)
        rol_limpio = validar_rol(nuevo_rol.strip())

        if admin_actual.id == usuario.id and rol_limpio != "Administrador":
            raise ValidacionError("No puedes cambiar tu propio rol de Administrador mientras tienes sesión activa.")

        usuario.nombre = nombre_limpio
        usuario.rol = rol_limpio
        self._usuario_dao.actualizar(usuario)
        return usuario

    def desactivar_usuario(self, usuario_id: int | str) -> Usuario:
        admin_actual = self._auth_service.requerir_administrador()
        usuario = self.consultar_usuario(usuario_id)

        if admin_actual.id == usuario.id:
            raise ValidacionError("No puedes desactivar tu propia cuenta mientras tienes sesión activa.")

        if not usuario.activo:
            raise ValidacionError(f"El usuario '{usuario.username}' ya se encuentra desactivado.")

        self._usuario_dao.desactivar(usuario.id)
        usuario.activo = False
        return usuario