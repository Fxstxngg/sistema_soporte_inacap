from __future__ import annotations
from cli.categoria_menu import CategoriaMenu
from cli.reporte_menu import ReporteMenu
from cli.solicitud_menu import SolicitudMenu
from cli.usuario_menu import UsuarioMenu
from services.auth_service import AuthService
from utils.exceptions import PermisoError


class MainMenu:
    """Menú principal dinámico según el perfil del usuario autenticado."""

    def __init__(
        self,
        auth_service: AuthService,
        solicitud_menu: SolicitudMenu | None = None,
        reporte_menu: ReporteMenu | None = None,
        categoria_menu: CategoriaMenu | None = None,
        usuario_menu: UsuarioMenu | None = None,
    ) -> None:
        self._auth_service = auth_service
        self._solicitud_menu = solicitud_menu
        self._reporte_menu = reporte_menu
        self._categoria_menu = categoria_menu
        self._usuario_menu = usuario_menu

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
                if self._solicitud_menu is not None:
                    self._solicitud_menu.mostrar()
                else:
                    print("\n[INFO] Módulo de solicitudes no inicializado.")
            elif opcion == "2":
                if self._reporte_menu is not None:
                    self._reporte_menu.mostrar()
                else:
                    print("\n[INFO] Módulo de reportes no inicializado.")
            elif opcion == "3":
                if self._categoria_menu is not None:
                    self._categoria_menu.mostrar()
                else:
                    print("\n[INFO] Módulo de categorías no inicializado.")
            elif opcion == "4":
                try:
                    self._auth_service.requerir_administrador()
                    if self._usuario_menu is not None:
                        self._usuario_menu.mostrar()
                    else:
                        print("\n[INFO] Módulo de usuarios no inicializado.")
                except PermisoError as error:
                    print(f"\n[ERROR] {error}")
            else:
                print("[!] Opción no válida.")
