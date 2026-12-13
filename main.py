from cli.login_menu import LoginMenu
from cli.main_menu import MainMenu
from database.connection import DatabaseConnection
from database.init_db import inicializar_base_datos
from services.auth_service import AuthService


def main() -> None:
    inicializar_base_datos()
    db = DatabaseConnection()
    auth_service = AuthService(db)
    login_menu = LoginMenu(auth_service)
    main_menu = MainMenu(auth_service)

    while True:
        usuario = login_menu.mostrar()
        if usuario is None:
            print("Saliendo del sistema. ¡Hasta pronto!")
            break
        main_menu.mostrar()


if __name__ == "__main__":
    main()
