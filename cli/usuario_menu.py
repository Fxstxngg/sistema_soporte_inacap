from __future__ import annotations
import getpass
from services.usuario_service import UsuarioService
from utils.exceptions import SoporteError


class UsuarioMenu:
    """Submenú de consola para la gestión de usuarios (RF02 - Solo Administrador)."""

    def __init__(self, usuario_service: UsuarioService) -> None:
        self._usuario_service = usuario_service

    def mostrar(self) -> None:
        while True:
            print("\n==============================================")
            print("        GESTIÓN DE USUARIOS (ADMIN)")
            print("==============================================")
            print("1. Listar todos los usuarios")
            print("2. Consultar usuario por ID")
            print("3. Registrar nuevo usuario")
            print("4. Modificar usuario (nombre y rol)")
            print("5. Desactivar usuario (borrado lógico)")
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
                    self._desactivar()
                else:
                    print("[!] Opción no válida. Intente nuevamente.")
            except SoporteError as error:
                print(f"\n[ERROR] {error}")

    def _listar(self) -> None:
        usuarios = self._usuario_service.listar_usuarios()
        print("\n--- LISTADO DE USUARIOS ---")
        if not usuarios:
            print("No hay usuarios registrados.")
            return
        for u in usuarios:
            print(f"  {u}")

    def _consultar_por_id(self) -> None:
        id_texto = input("Ingrese el ID del usuario: ").strip()
        usuario = self._usuario_service.consultar_usuario(id_texto)
        print(f"\n[OK] Usuario encontrado: {usuario}")

    def _registrar(self) -> None:
        print("\n--- REGISTRAR NUEVO USUARIO ---")
        username = input("Nombre de usuario (mín. 4 caracteres): ")
        nombre = input("Nombre completo: ")
        print("Perfiles disponibles: 1 = Administrador | 2 = Operador")
        opcion_rol = input("Seleccione perfil (1 o 2): ").strip()

        if opcion_rol == "1":
            rol = "Administrador"
        elif opcion_rol == "2":
            rol = "Operador"
        else:
            rol = opcion_rol  # Deja que UsuarioService lance ValidacionError si es inválido

        password = getpass.getpass("Contraseña (mín. 6 caracteres, oculta al escribir): ")
        usuario = self._usuario_service.registrar_usuario(username, password, nombre, rol)
        print(f"\n[OK] Usuario registrado correctamente: {usuario}")

    def _modificar(self) -> None:
        print("\n--- MODIFICAR USUARIO ---")
        id_texto = input("ID del usuario a modificar: ").strip()
        usuario_actual = self._usuario_service.consultar_usuario(id_texto)
        print(f"Seleccionado: {usuario_actual}")

        nuevo_nombre = input(f"Nuevo nombre [{usuario_actual.nombre}]: ").strip() or usuario_actual.nombre
        print("Perfiles disponibles: 1 = Administrador | 2 = Operador (Enter para mantener actual)")
        opcion_rol = input(f"Nuevo perfil [{usuario_actual.rol}]: ").strip()

        if opcion_rol == "":
            nuevo_rol = usuario_actual.rol
        elif opcion_rol == "1":
            nuevo_rol = "Administrador"
        elif opcion_rol == "2":
            nuevo_rol = "Operador"
        else:
            nuevo_rol = opcion_rol

        actualizado = self._usuario_service.modificar_usuario(id_texto, nuevo_nombre, nuevo_rol)
        print(f"\n[OK] Usuario actualizado: {actualizado}")

    def _desactivar(self) -> None:
        print("\n--- DESACTIVAR USUARIO ---")
        id_texto = input("ID del usuario a desactivar: ").strip()
        usuario = self._usuario_service.consultar_usuario(id_texto)
        confirmacion = input(f"¿Confirma desactivar a {usuario.nombre} (@{usuario.username})? (s/n): ").strip().lower()
        if confirmacion != "s":
            print("[INFO] Operación cancelada.")
            return

        desactivado = self._usuario_service.desactivar_usuario(id_texto)
        print(f"\n[OK] Usuario desactivado lógicamente: {desactivado}")