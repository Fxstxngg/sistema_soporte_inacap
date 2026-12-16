from cli.login_menu import LoginMenu
from cli.main_menu import MainMenu
from cli.solicitud_menu import SolicitudMenu
from cli.usuario_menu import UsuarioMenu
from database.connection import DatabaseConnection
from database.init_db import inicializar_base_datos
from dao.historial_dao import HistorialDAO
from dao.solicitud_dao import SolicitudDAO
from dao.usuario_dao import UsuarioDAO
from services.auth_service import AuthService
from services.solicitud_service import SolicitudService
from services.usuario_service import UsuarioService


def main() -> None:
    inicializar_base_datos()
    db = DatabaseConnection()

    auth_service = AuthService(db)
    usuario_dao = UsuarioDAO(db)
    solicitud_dao = SolicitudDAO(db)
    historial_dao = HistorialDAO(db)

    usuario_service = UsuarioService(usuario_dao, auth_service)
    solicitud_service = SolicitudService(
        solicitud_dao, historial_dao, usuario_dao, auth_service
    )

    login_menu = LoginMenu(auth_service)
    solicitud_menu = SolicitudMenu(solicitud_service)
    usuario_menu = UsuarioMenu(usuario_service)
    main_menu = MainMenu(
        auth_service,
        solicitud_menu=solicitud_menu,
        usuario_menu=usuario_menu,
    )

    while True:
        usuario = login_menu.mostrar()
        if usuario is None:
            print("Saliendo del sistema. ¡Hasta pronto!")
            break
        main_menu.mostrar()


if __name__ == "__main__":
    main()