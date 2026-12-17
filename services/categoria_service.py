from __future__ import annotations
from dao.categoria_dao import CategoriaDAO
from models.categoria import Categoria
from services.auth_service import AuthService
from utils.exceptions import RegistroNoEncontradoError, ValidacionError
from utils.validators import validar_texto_no_vacio


class CategoriaService:
    """Reglas de negocio y control de permisos para categorías de soporte."""

    def __init__(self, categoria_dao: CategoriaDAO, auth_service: AuthService) -> None:
        self._dao = categoria_dao
        self._auth = auth_service

    def listar_categorias(self, solo_activas: bool = True) -> list[Categoria]:
        usuario = self._auth.requerir_autenticacion()
        if not solo_activas and not usuario.es_administrador():
            solo_activas = True
        return self._dao.listar(solo_activas=solo_activas)

    def registrar_categoria(self, nombre: str, descripcion: str) -> Categoria:
        self._auth.requerir_administrador()
        nombre_limpio = validar_texto_no_vacio(nombre, "nombre de categoría", min_largo=3)
        desc_limpia = validar_texto_no_vacio(descripcion, "descripción", min_largo=5)

        if self._dao.existe_nombre(nombre_limpio):
            raise ValidacionError(f"Ya existe una categoría registrada con el nombre '{nombre_limpio}'.")

        nueva = Categoria(nombre=nombre_limpio, descripcion=desc_limpia, activa=True)
        nuevo_id = self._dao.crear(nueva)
        return Categoria(id=nuevo_id, nombre=nombre_limpio, descripcion=desc_limpia, activa=True)

    def modificar_categoria(
        self, categoria_id: int, nuevo_nombre: str, nueva_descripcion: str
    ) -> Categoria:
        self._auth.requerir_administrador()
        categoria = self._dao.obtener_por_id(categoria_id)
        if categoria is None:
            raise RegistroNoEncontradoError(f"No existe una categoría con ID {categoria_id}.")

        nombre_limpio = validar_texto_no_vacio(nuevo_nombre, "nombre de categoría", min_largo=3)
        desc_limpia = validar_texto_no_vacio(nueva_descripcion, "descripción", min_largo=5)

        if self._dao.existe_nombre(nombre_limpio, excluir_id=categoria_id):
            raise ValidacionError(f"Ya existe otra categoría con el nombre '{nombre_limpio}'.")

        categoria.nombre = nombre_limpio
        categoria.descripcion = desc_limpia
        self._dao.actualizar(categoria)
        return categoria

    def desactivar_categoria(self, categoria_id: int) -> None:
        self._auth.requerir_administrador()
        categoria = self._dao.obtener_por_id(categoria_id)
        if categoria is None:
            raise RegistroNoEncontradoError(f"No existe una categoría con ID {categoria_id}.")
        if not categoria.activa:
            raise ValidacionError(f"La categoría '{categoria.nombre}' ya se encuentra desactivada.")
        self._dao.cambiar_estado_activo(categoria_id, False)

    def reactivar_categoria(self, categoria_id: int) -> None:
        self._auth.requerir_administrador()
        categoria = self._dao.obtener_por_id(categoria_id)
        if categoria is None:
            raise RegistroNoEncontradoError(f"No existe una categoría con ID {categoria_id}.")
        if categoria.activa:
            raise ValidacionError(f"La categoría '{categoria.nombre}' ya se encuentra activa.")
        self._dao.cambiar_estado_activo(categoria_id, True)
