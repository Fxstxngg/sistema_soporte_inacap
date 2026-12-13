from database.connection import DatabaseConnection


def main() -> None:
    db = DatabaseConnection()
    usuarios = db.ejecutar_consulta("SELECT username, rol FROM usuarios WHERE activo = 1")
    print("=== Sistema de Gestión de Solicitudes de Soporte ===")
    print(f"Conexión exitosa. Usuarios activos disponibles: {len(usuarios)}")


if __name__ == "__main__":
    main()
