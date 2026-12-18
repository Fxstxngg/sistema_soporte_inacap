from __future__ import annotations
from config.settings import ESTADOS_VALIDOS, PRIORIDADES_VALIDAS
from services.solicitud_service import SolicitudService
from utils.exceptions import SoporteError, ValidacionError


class SolicitudMenu:
    """Submenú de consola para gestión de solicitudes y flujo de estados (RF03 y RF05)."""

    def __init__(self, solicitud_service: SolicitudService) -> None:
        self._solicitud_service = solicitud_service

    def mostrar(self) -> None:
        while True:
            print("\n==============================================")
            print("     GESTIÓN DE SOLICITUDES Y FLUJO (RF03/05)")
            print("==============================================")
            print("1. Listar solicitudes vigentes")
            print("2. Consultar solicitud por ID")
            print("3. Registrar nueva solicitud")
            print("4. Modificar solicitud existente")
            print("5. Avanzar estado de solicitud (flujo BPMN)")
            print("6. Ver historial / trazabilidad de solicitud")
            print("7. Cancelar solicitud (borrado lógico)")
            print("0. Volver al menú principal")

            opcion = input("Seleccione una opción: ").strip()

            try:
                if opcion == "0":
                    break
                elif opcion == "1":
                    self._listar()
                elif opcion == "2":
                    self._consultar_por_id()
                elif opcion == "3":
                    self._registrar()
                elif opcion == "4":
                    self._modificar()
                elif opcion == "5":
                    self._cambiar_estado()
                elif opcion == "6":
                    self._ver_historial()
                elif opcion == "7":
                    self._cancelar()
                else:
                    print("[!] Opción no válida. Intente nuevamente.")
            except SoporteError as error:
                print(f"\n[ERROR] {error}")

    def _seleccionar_prioridad(self, prioridad_actual: str | None = None) -> str:
        opciones = {
            str(indice): prioridad
            for indice, prioridad in enumerate(PRIORIDADES_VALIDAS, start=1)
        }
        print("Prioridades disponibles:")
        for numero, nombre in opciones.items():
            print(f"  [{numero}] {nombre}")

        if prioridad_actual is not None:
            prompt = f"Seleccione prioridad (1-{len(opciones)}, Enter para mantener '{prioridad_actual}'): "
        else:
            prompt = f"Seleccione prioridad (1-{len(opciones)}): "

        seleccion = input(prompt).strip()
        if seleccion == "" and prioridad_actual is not None:
            return prioridad_actual
        if seleccion not in opciones:
            raise ValidacionError(
                f"Opción de prioridad no válida ('{seleccion}'). "
                f"Debe ingresar un número del 1 al {len(opciones)}."
            )
        return opciones[seleccion]

    def _listar(self) -> None:
        solicitudes = self._solicitud_service.listar_solicitudes()
        print("\n--- SOLICITUDES VIGENTES ---")
        if not solicitudes:
            print("No hay solicitudes registradas.")
            return
        for s in solicitudes:
            print(f"  {s}")

    def _consultar_por_id(self) -> None:
        id_texto = input("Ingrese el ID de la solicitud: ").strip()
        solicitud = self._solicitud_service.consultar_solicitud(id_texto, incluir_canceladas=True)
        print(f"\n[OK] Detalle de solicitud:\n  {solicitud}")

    def _registrar(self) -> None:
        print("\n--- REGISTRAR NUEVA SOLICITUD ---")
        solicitante = input("Nombre del solicitante: ")
        descripcion = input("Descripción del problema: ")

        categorias = self._solicitud_service.obtener_categorias_activas()
        print("Categorías activas:", ", ".join(f"{c['id']}={c['nombre']}" for c in categorias))
        cat_id = input("ID de categoría: ").strip()

        prioridad = self._seleccionar_prioridad()

        responsables = self._solicitud_service.obtener_responsables_activos()
        print("Responsables activos:", ", ".join(f"{u.id}={u.nombre}" for u in responsables))
        resp_id = input("ID de responsable (Enter para dejar sin asignar): ").strip() or None

        creada = self._solicitud_service.registrar_solicitud(
            solicitante, descripcion, cat_id, prioridad, resp_id
        )
        print(f"\n[OK] Solicitud registrada:\n  {creada}")

    def _modificar(self) -> None:
        print("\n--- MODIFICAR SOLICITUD ---")
        id_texto = input("ID de la solicitud a modificar: ").strip()
        actual = self._solicitud_service.consultar_solicitud(id_texto)
        print(f"Actual:\n  {actual}")

        solicitante = input(f"Solicitante [{actual.solicitante}]: ").strip() or actual.solicitante
        descripcion = input(f"Descripción [{actual.descripcion}]: ").strip() or actual.descripcion

        categorias = self._solicitud_service.obtener_categorias_activas()
        print("Categorías activas:", ", ".join(f"{c['id']}={c['nombre']}" for c in categorias))
        cat_id = input(f"ID categoría [{actual.categoria_id}]: ").strip() or actual.categoria_id

        prioridad = self._seleccionar_prioridad(prioridad_actual=actual.prioridad)

        responsables = self._solicitud_service.obtener_responsables_activos()
        print("Responsables activos:", ", ".join(f"{u.id}={u.nombre}" for u in responsables))
        resp_in = input(f"ID responsable [{actual.responsable_id or 'Ninguno'}]: ").strip()
        resp_id = resp_in if resp_in != "" else actual.responsable_id

        actualizada = self._solicitud_service.modificar_solicitud(
            id_texto, solicitante, descripcion, cat_id, prioridad, resp_id
        )
        print(f"\n[OK] Solicitud actualizada:\n  {actualizada}")

    def _cambiar_estado(self) -> None:
        print("\n--- CAMBIAR ESTADO DE SOLICITUD ---")
        print("Flujo permitido: Pendiente -> En proceso -> Resuelta -> Cerrada")
        id_texto = input("ID de la solicitud: ").strip()
        actual = self._solicitud_service.consultar_solicitud(id_texto)
        print(f"Estado actual: {actual.estado}")
        print(f"Opciones de estado: {' | '.join(ESTADOS_VALIDOS)}")

        siguientes = self._solicitud_service.TRANSICIONES_PERMITIDAS.get(actual.estado, ())
        if siguientes:
            print(f"Siguiente estado permitido: {siguientes[0]}")
        else:
            print("Esta solicitud ya está Cerrada.")

        nuevo_estado = input("Ingrese nuevo estado (no distingue mayúsculas/minúsculas): ").strip()
        comentario = input("Comentario / detalle de gestión: ")

        actualizada = self._solicitud_service.cambiar_estado(id_texto, nuevo_estado, comentario)
        print(f"\n[OK] Estado actualizado:\n  {actualizada}")

    def _ver_historial(self) -> None:
        id_texto = input("ID de la solicitud para ver historial: ").strip()
        historial = self._solicitud_service.consultar_historial(id_texto)
        print(f"\n--- TRAZABILIDAD SOLICITUD #{id_texto} ---")
        for evento in historial:
            print(evento)

    def _cancelar(self) -> None:
        print("\n--- CANCELAR SOLICITUD (BORRADO LÓGICO) ---")
        id_texto = input("ID de la solicitud a cancelar: ").strip()
        solicitud = self._solicitud_service.consultar_solicitud(id_texto)
        print(f"Seleccionada:\n  {solicitud}")
        motivo = input("Motivo de cancelación: ")
        confirmacion = input("¿Confirma cancelar esta solicitud? (s/n): ").strip().lower()
        if confirmacion != "s":
            print("[INFO] Operación cancelada.")
            return

        self._solicitud_service.cancelar_solicitud(id_texto, motivo)
        print(f"\n[OK] Solicitud #{id_texto} cancelada lógicamente.")
