from __future__ import annotations
from services.auth_service import AuthService
from services.categoria_service import CategoriaService
from utils.exceptions import SoporteError
from utils.validators import validar_entero_positivo


class CategoriaMenu:
    """Submenú de consola para consultar y administrar categorías de soporte."""

    def __init__(
        self, categoria_service: CategoriaService, auth_service: AuthService
    ) -> None:
        self._service = categoria_service
        self._auth = auth_service

    def mostrar(self) -> None:
        while True:
            usuario = self._auth.requerir_autenticacion()
            print("\n=== GESTIÓN DE CATEGORÍAS ===")
            print("1. Listar categorías activas")
            if usuario.es_administrador():
                print("2. Listar todas las categorías (incluye desactivadas)")
                print("3. Registrar nueva categoría")
                print("4. Modificar categoría")
                print("5. Desactivar categoría")
                print("6. Reactivar categoría")
            print("0. Volver al menú principal")

            opcion = input("Seleccione una opción: ").strip()

            try:
                if opcion == "0":
                    break
                elif opcion == "1":
                    self._mostrar_listado(solo_activas=True)
                elif opcion == "2" and usuario.es_administrador():
                    self._mostrar_listado(solo_activas=False)
                elif opcion == "3" and usuario.es_administrador():
                    self._registrar()
                elif opcion == "4" and usuario.es_administrador():
                    self._modificar()
                elif opcion == "5" and usuario.es_administrador():
                    self._cambiar_estado(activar=False)
                elif opcion == "6" and usuario.es_administrador():
                    self._cambiar_estado(activar=True)
                else:
                    print("[!] Opción no válida o sin permisos suficientes.")
            except SoporteError as error:
                print(f"\n[ERROR] {error}")

    def _mostrar_listado(self, solo_activas: bool) -> None:
        categorias = self._service.listar_categorias(solo_activas=solo_activas)
        if not categorias:
            print("\n[INFO] No hay categorías registradas para mostrar.")
            return
        print("\n--- Categorías de Soporte ---")
        for cat in categorias:
            print(f"  {cat}")

    def _registrar(self) -> None:
        nombre = input("Nombre de la nueva categoría: ")
        descripcion = input("Descripción: ")
        creada = self._service.registrar_categoria(nombre, descripcion)
        print(f"\n[OK] Categoría registrada: {creada}")

    def _modificar(self) -> None:
        self._mostrar_listado(solo_activas=False)
        cat_id = validar_entero_positivo(input("\nID de la categoría a modificar: "), "ID")
        nuevo_nombre = input("Nuevo nombre: ")
        nueva_desc = input("Nueva descripción: ")
        actualizada = self._service.modificar_categoria(cat_id, nuevo_nombre, nueva_desc)
        print(f"\n[OK] Categoría actualizada: {actualizada}")

    def _cambiar_estado(self, activar: bool) -> None:
        self._mostrar_listado(solo_activas=False)
        accion = "reactivar" if activar else "desactivar"
        cat_id = validar_entero_positivo(input(f"\nID de la categoría a {accion}: "), "ID")
        if activar:
            self._service.reactivar_categoria(cat_id)
            print("\n[OK] Categoría reactivada correctamente.")
        else:
            self._service.desactivar_categoria(cat_id)
            print("\n[OK] Categoría desactivada correctamente.")
