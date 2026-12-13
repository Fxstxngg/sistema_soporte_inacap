from cli.categoria_menu import CategoriaMenu
from cli.reporte_menu import ReporteMenu
from services.auth_service import AuthService
from utils.exceptions import PermisoError


class MainMenu:
    """Menú principal dinámico según el perfil del usuario autenticado."""

    def __init__(
        self,
        auth_service: AuthService,
        categoria_menu: CategoriaMenu,
        reporte_menu: ReporteMenu,
    ) -> None:
        self._auth_service = auth_service
        self._categoria_menu = categoria_menu
        self._reporte_menu = reporte_menu

    def mostrar(self) -> None:
        while self._auth_service.usuario_actual is not None:
            usuario = self._auth_service.usuario_actual
            print("\n----------------------------------------------")
            print(f" Sesión activa: {usuario.nombre} | Perfil: {usuario.rol}")
            print("----------------------------------------------")
            print("1. Gestión de Solicitudes de Soporte")
            print("2. Consultas y Reportes")
            print("3. Gestión de Categorías")
            if usuario.es_administrador():
                print("4. Gestión de Usuarios (Solo Administrador)")
            print("0. Cerrar sesión")

            opcion = input("Seleccione una opción: ").strip()

            if opcion == "0":
                self._auth_service.cerrar_sesion()
                print("\n[OK] Sesión cerrada correctamente.")
            elif opcion == "1":
                print("\n[INFO] Módulo de solicitudes pendiente de integración con HU-05/HU-06.")
            elif opcion == "2":
                self._reporte_menu.mostrar()
            elif opcion == "3":
                self._categoria_menu.mostrar()
            elif opcion == "4":
                try:
                    self._auth_service.requerir_administrador()
                    print("\n[INFO] Módulo de usuarios pendiente de integración con HU-03.")
                except PermisoError as error:
                    print(f"\n[ERROR] {error}")
            else:
                print("[!] Opción no válida.")
