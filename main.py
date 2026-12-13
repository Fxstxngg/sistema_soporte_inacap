from cli.categoria_menu import CategoriaMenu
from cli.login_menu import LoginMenu
from cli.main_menu import MainMenu
from cli.reporte_menu import ReporteMenu
from dao.categoria_dao import CategoriaDAO
from dao.reporte_dao import ReporteDAO
from database.connection import DatabaseConnection
from database.init_db import inicializar_base_datos
from services.auth_service import AuthService
from services.categoria_service import CategoriaService
from services.reporte_service import ReporteService


def main() -> None:
    inicializar_base_datos()
    db = DatabaseConnection()

    auth_service = AuthService(db)
    categoria_service = CategoriaService(CategoriaDAO(db), auth_service)
    reporte_service = ReporteService(ReporteDAO(db), auth_service)

    login_menu = LoginMenu(auth_service)
    categoria_menu = CategoriaMenu(categoria_service, auth_service)
    reporte_menu = ReporteMenu(reporte_service)
    main_menu = MainMenu(auth_service, categoria_menu, reporte_menu)

    while True:
        usuario = login_menu.mostrar()
        if usuario is None:
            print("Saliendo del sistema. ¡Hasta pronto!")
            break
        main_menu.mostrar()


if __name__ == "__main__":
    main()
