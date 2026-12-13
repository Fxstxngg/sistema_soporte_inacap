from __future__ import annotations
import getpass
from models.usuario import Usuario
from services.auth_service import AuthService
from utils.exceptions import AuthError, ValidacionError


class LoginMenu:
    """Interfaz de consola para el inicio de sesión y cierre del programa."""

    def __init__(self, auth_service: AuthService) -> None:
        self._auth_service = auth_service

    def mostrar(self) -> Usuario | None:
        while True:
            print("\n==============================================")
            print("   SISTEMA DE GESTIÓN DE SOPORTE TÉCNICO")
            print("==============================================")
            print("1. Iniciar sesión")
            print("0. Salir del sistema")
            opcion = input("Seleccione una opción: ").strip()

            if opcion == "0":
                return None

            if opcion == "1":
                usuario = self._intentar_login()
                if usuario is not None:
                    return usuario
            else:
                print("[!] Opción no válida. Intente nuevamente.")

    def _intentar_login(self) -> Usuario | None:
        username = input("Usuario: ")
        password = getpass.getpass("Contraseña (oculta al escribir): ")
        try:
            usuario = self._auth_service.iniciar_sesion(username, password)
            print(f"\n[OK] Bienvenido/a, {usuario.nombre} ({usuario.rol}).")
            return usuario
        except (AuthError, ValidacionError) as error:
            print(f"\n[ERROR] {error}")
            return None
