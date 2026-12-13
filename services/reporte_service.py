from __future__ import annotations
from config.settings import ESTADOS_VALIDOS
from dao.reporte_dao import ReporteDAO
from services.auth_service import AuthService
from utils.exceptions import RegistroNoEncontradoError, ValidacionError


class ReporteService:
    """Lógica de consultas y reportes de gestión sobre solicitudes activas."""

    def __init__(self, reporte_dao: ReporteDAO, auth_service: AuthService) -> None:
        self._dao = reporte_dao
        self._auth = auth_service

    def listar_todas(self) -> list[dict]:
        self._auth.requerir_autenticacion()
        return self._dao.listar_solicitudes_activas()

    def buscar_por_id(self, solicitud_id: int) -> dict:
        self._auth.requerir_autenticacion()
        if not isinstance(solicitud_id, int) or solicitud_id <= 0:
            raise ValidacionError("El identificador de solicitud debe ser un entero positivo.")
        solicitud = self._dao.buscar_solicitud_por_id(solicitud_id)
        if solicitud is None:
            raise RegistroNoEncontradoError(
                f"No se encontró ninguna solicitud activa con ID {solicitud_id}."
            )
        return solicitud

    def listar_pendientes(self) -> list[dict]:
        self._auth.requerir_autenticacion()
        return self._dao.listar_solicitudes_pendientes()

    def obtener_resumen_estados(self) -> dict[str, int]:
        self._auth.requerir_autenticacion()
        conteo = {estado: 0 for estado in ESTADOS_VALIDOS}
        for fila in self._dao.resumir_cantidades_por_estado():
            estado = fila["estado"]
            if estado in conteo:
                conteo[estado] = int(fila["total"])
        return conteo
