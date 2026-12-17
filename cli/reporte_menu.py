from __future__ import annotations
from services.reporte_service import ReporteService
from utils.exceptions import SoporteError
from utils.validators import validar_entero_positivo


class ReporteMenu:
    """Submenú de consola para consultas y reportes de solicitudes (RF06)."""

    def __init__(self, reporte_service: ReporteService) -> None:
        self._service = reporte_service

    def mostrar(self) -> None:
        while True:
            print("\n=== CONSULTAS Y REPORTES DE SOPORTE ===")
            print("1. Listar todas las solicitudes")
            print("2. Buscar solicitud por identificador (ID)")
            print("3. Visualizar solicitudes pendientes")
            print("4. Resumen de cantidades por estado")
            print("0. Volver al menú principal")

            opcion = input("Seleccione una opción: ").strip()

            try:
                if opcion == "0":
                    break
                elif opcion == "1":
                    solicitudes = self._service.listar_todas()
                    self._imprimir_solicitudes("Listado General de Solicitudes", solicitudes)
                elif opcion == "2":
                    sol_id = validar_entero_positivo(input("Ingrese el ID de la solicitud: "), "ID")
                    solicitud = self._service.buscar_por_id(sol_id)
                    self._imprimir_detalle(solicitud)
                elif opcion == "3":
                    pendientes = self._service.listar_pendientes()
                    self._imprimir_solicitudes("Solicitudes en Estado Pendiente", pendientes)
                elif opcion == "4":
                    self._mostrar_resumen_estados()
                else:
                    print("[!] Opción no válida.")
            except SoporteError as error:
                print(f"\n[ERROR] {error}")

    def _imprimir_solicitudes(self, titulo: str, solicitudes: list[dict]) -> None:
        print(f"\n--- {titulo} ---")
        if not solicitudes:
            print("[INFO] No se encontraron solicitudes para esta consulta.")
            return
        for s in solicitudes:
            print(
                f"ID #{s['id']} | [{s['estado']}] ({s['prioridad']}) | "
                f"Cat: {s['categoria']} | Solicitante: {s['solicitante']} | "
                f"Resp: {s['responsable']} | Fecha: {s['fecha_creacion']}"
            )
            print(f"   Descripción: {s['descripcion']}")

    def _imprimir_detalle(self, s: dict) -> None:
        print("\n--- Detalle de Solicitud ---")
        print(f"ID:           #{s['id']}")
        print(f"Solicitante:  {s['solicitante']}")
        print(f"Categoría:    {s['categoria']}")
        print(f"Prioridad:    {s['prioridad']}")
        print(f"Estado:       {s['estado']}")
        print(f"Responsable:  {s['responsable']}")
        print(f"Fecha:        {s['fecha_creacion']}")
        print(f"Descripción:  {s['descripcion']}")

    def _mostrar_resumen_estados(self) -> None:
        resumen = self._service.obtener_resumen_estados()
        total_general = sum(resumen.values())
        print("\n--- Resumen de Solicitudes por Estado ---")
        for estado, cantidad in resumen.items():
            print(f"  * {estado:<12}: {cantidad}")
        print(f"  -------------------------")
        print(f"  Total activas : {total_general}")
