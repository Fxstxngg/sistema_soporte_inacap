from __future__ import annotations
from datetime import datetime
from dao.historial_dao import HistorialDAO
from dao.solicitud_dao import SolicitudDAO
from dao.usuario_dao import UsuarioDAO
from models.historial_solicitud import HistorialSolicitud
from models.solicitud import Solicitud
from models.usuario import Usuario
from services.auth_service import AuthService
from utils.exceptions import (
    RegistroNoEncontradoError,
    TransicionEstadoError,
    ValidacionError,
)
from utils.validators import (
    validar_entero_positivo,
    validar_estado,
    validar_prioridad,
    validar_texto_no_vacio,
)


class SolicitudService:
    """Reglas de negocio para RF03 (Solicitudes) y RF05 (Flujo y Trazabilidad)."""

    TRANSICIONES_PERMITIDAS: dict[str, tuple[str, ...]] = {
        "Pendiente": ("En proceso",),
        "En proceso": ("Resuelta",),
        "Resuelta": ("Cerrada",),
        "Cerrada": (),
    }

    def __init__(
        self,
        solicitud_dao: SolicitudDAO,
        historial_dao: HistorialDAO,
        usuario_dao: UsuarioDAO,
        auth_service: AuthService,
    ) -> None:
        self._solicitud_dao = solicitud_dao
        self._historial_dao = historial_dao
        self._usuario_dao = usuario_dao
        self._auth_service = auth_service

    def registrar_solicitud(
        self,
        solicitante: str,
        descripcion: str,
        categoria_id: int | str,
        prioridad: str,
        responsable_id: int | str | None = None,
    ) -> Solicitud:
        usuario_actual = self._auth_service.requerir_autenticacion()

        solicitante_limpio = validar_texto_no_vacio(solicitante, "solicitante", min_largo=2)
        descripcion_limpia = validar_texto_no_vacio(descripcion, "descripción", min_largo=5)
        cat_id = validar_entero_positivo(str(categoria_id), "categoría")
        prioridad_valida = validar_prioridad(prioridad.strip())

        categoria = self._solicitud_dao.obtener_categoria_activa(cat_id)
        if categoria is None:
            raise ValidacionError(f"La categoría ID {cat_id} no existe o está desactivada.")

        resp_id_valido = self._validar_responsable(responsable_id)
        ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        nueva_solicitud = Solicitud(
            solicitante=solicitante_limpio,
            descripcion=descripcion_limpia,
            categoria_id=cat_id,
            fecha_creacion=ahora,
            prioridad=prioridad_valida,
            estado="Pendiente",
            responsable_id=resp_id_valido,
            activa=True,
        )
        nuevo_id = self._solicitud_dao.crear(nueva_solicitud)

        self._historial_dao.registrar(
            HistorialSolicitud(
                solicitud_id=nuevo_id,
                usuario_id=usuario_actual.id,
                estado_anterior=None,
                estado_nuevo="Pendiente",
                comentario="Solicitud creada en el sistema.",
                fecha_cambio=ahora,
            )
        )

        return self._solicitud_dao.obtener_por_id(nuevo_id)

    def listar_solicitudes(self, incluir_canceladas: bool = False) -> list[Solicitud]:
        self._auth_service.requerir_autenticacion()
        return self._solicitud_dao.listar_todas(incluir_canceladas=incluir_canceladas)

    def consultar_solicitud(
        self, solicitud_id: int | str, incluir_canceladas: bool = False
    ) -> Solicitud:
        self._auth_service.requerir_autenticacion()
        id_valido = validar_entero_positivo(str(solicitud_id), "ID de solicitud")
        solicitud = self._solicitud_dao.obtener_por_id(
            id_valido, incluir_canceladas=incluir_canceladas
        )
        if solicitud is None:
            raise RegistroNoEncontradoError(
                f"No se encontró una solicitud vigente con ID {id_valido}."
            )
        return solicitud

    def modificar_solicitud(
        self,
        solicitud_id: int | str,
        solicitante: str,
        descripcion: str,
        categoria_id: int | str,
        prioridad: str,
        responsable_id: int | str | None,
    ) -> Solicitud:
        usuario_actual = self._auth_service.requerir_autenticacion()
        solicitud = self.consultar_solicitud(solicitud_id)

        if solicitud.estado == "Cerrada":
            raise TransicionEstadoError(
                "No se puede modificar una solicitud que ya se encuentra Cerrada."
            )

        solicitante_limpio = validar_texto_no_vacio(solicitante, "solicitante", min_largo=2)
        descripcion_limpia = validar_texto_no_vacio(descripcion, "descripción", min_largo=5)
        cat_id = validar_entero_positivo(str(categoria_id), "categoría")
        prioridad_valida = validar_prioridad(prioridad.strip())

        if self._solicitud_dao.obtener_categoria_activa(cat_id) is None:
            raise ValidacionError(f"La categoría ID {cat_id} no existe o está desactivada.")

        resp_id_valido = self._validar_responsable(responsable_id)

        solicitud.solicitante = solicitante_limpio
        solicitud.descripcion = descripcion_limpia
        solicitud.categoria_id = cat_id
        solicitud.prioridad = prioridad_valida
        solicitud.responsable_id = resp_id_valido

        self._solicitud_dao.actualizar(solicitud)

        ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._historial_dao.registrar(
            HistorialSolicitud(
                solicitud_id=solicitud.id,
                usuario_id=usuario_actual.id,
                estado_anterior=solicitud.estado,
                estado_nuevo=solicitud.estado,
                comentario="Datos generales de la solicitud actualizados.",
                fecha_cambio=ahora,
            )
        )
        return self._solicitud_dao.obtener_por_id(solicitud.id)

    def cambiar_estado(
        self, solicitud_id: int | str, nuevo_estado: str, comentario: str
    ) -> Solicitud:
        usuario_actual = self._auth_service.requerir_autenticacion()
        solicitud = self.consultar_solicitud(solicitud_id)

        estado_destino = validar_estado(nuevo_estado.strip())
        comentario_limpio = validar_texto_no_vacio(comentario, "comentario de gestión", min_largo=3)

        permitidos = self.TRANSICIONES_PERMITIDAS.get(solicitud.estado, ())
        if estado_destino not in permitidos:
            detalle_permitido = (
                f"Solo puede avanzar a: {', '.join(permitidos)}."
                if permitidos
                else "La solicitud ya está en estado final (Cerrada) y no admite más cambios."
            )
            raise TransicionEstadoError(
                f"Transición no permitida de '{solicitud.estado}' a '{estado_destino}'. {detalle_permitido}"
            )

        estado_anterior = solicitud.estado
        self._solicitud_dao.actualizar_estado(solicitud.id, estado_destino)

        ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._historial_dao.registrar(
            HistorialSolicitud(
                solicitud_id=solicitud.id,
                usuario_id=usuario_actual.id,
                estado_anterior=estado_anterior,
                estado_nuevo=estado_destino,
                comentario=comentario_limpio,
                fecha_cambio=ahora,
            )
        )
        return self._solicitud_dao.obtener_por_id(solicitud.id)

    def cancelar_solicitud(self, solicitud_id: int | str, motivo: str) -> bool:
        usuario_actual = self._auth_service.requerir_autenticacion()
        solicitud = self.consultar_solicitud(solicitud_id)

        if solicitud.estado == "Cerrada":
            raise TransicionEstadoError("No se puede cancelar una solicitud que ya fue Cerrada.")

        motivo_limpio = validar_texto_no_vacio(motivo, "motivo de cancelación", min_largo=4)
        self._solicitud_dao.desactivar(solicitud.id)

        ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._historial_dao.registrar(
            HistorialSolicitud(
                solicitud_id=solicitud.id,
                usuario_id=usuario_actual.id,
                estado_anterior=solicitud.estado,
                estado_nuevo=solicitud.estado,
                comentario=f"Solicitud cancelada (borrado lógico): {motivo_limpio}",
                fecha_cambio=ahora,
            )
        )
        return True

    def consultar_historial(self, solicitud_id: int | str) -> list[HistorialSolicitud]:
        solicitud = self.consultar_solicitud(solicitud_id, incluir_canceladas=True)
        return self._historial_dao.listar_por_solicitud(solicitud.id)

    def obtener_categorias_activas(self) -> list[dict]:
        self._auth_service.requerir_autenticacion()
        filas = self._solicitud_dao.listar_categorias_activas()
        return [{"id": f["id"], "nombre": f["nombre"]} for f in filas]

    def obtener_responsables_activos(self) -> list[Usuario]:
        self._auth_service.requerir_autenticacion()
        return self._usuario_dao.listar_todos(solo_activos=True)

    def _validar_responsable(self, responsable_id: int | str | None) -> int | None:
        if responsable_id is None or str(responsable_id).strip() == "":
            return None
        resp_id = validar_entero_positivo(str(responsable_id), "responsable")
        usuario = self._usuario_dao.obtener_por_id(resp_id)
        if usuario is None or not usuario.activo:
            raise ValidacionError(f"El usuario responsable ID {resp_id} no existe o está inactivo.")
        return resp_id