from datetime import datetime
from database.connection import DatabaseConnection
from utils.security import hashear_password
from contextlib import closing


def inicializar_base_datos() -> None:
    db = DatabaseConnection()

    script_tablas = """
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        nombre TEXT NOT NULL,
        rol TEXT NOT NULL CHECK (rol IN ('Administrador', 'Operador')),
        activo INTEGER NOT NULL DEFAULT 1 CHECK (activo IN (0, 1))
    );

    CREATE TABLE IF NOT EXISTS categorias (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL UNIQUE,
        descripcion TEXT NOT NULL,
        activa INTEGER NOT NULL DEFAULT 1 CHECK (activa IN (0, 1))
    );

    CREATE TABLE IF NOT EXISTS solicitudes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        solicitante TEXT NOT NULL,
        descripcion TEXT NOT NULL,
        categoria_id INTEGER NOT NULL,
        fecha_creacion TEXT NOT NULL,
        prioridad TEXT NOT NULL CHECK (prioridad IN ('Baja', 'Media', 'Alta', 'Crítica')),
        estado TEXT NOT NULL DEFAULT 'Pendiente'
            CHECK (estado IN ('Pendiente', 'En proceso', 'Resuelta', 'Cerrada')),
        responsable_id INTEGER,
        activa INTEGER NOT NULL DEFAULT 1 CHECK (activa IN (0, 1)),
        FOREIGN KEY (categoria_id) REFERENCES categorias(id),
        FOREIGN KEY (responsable_id) REFERENCES usuarios(id)
    );

    CREATE TABLE IF NOT EXISTS historial_solicitudes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        solicitud_id INTEGER NOT NULL,
        usuario_id INTEGER NOT NULL,
        estado_anterior TEXT,
        estado_nuevo TEXT NOT NULL,
        comentario TEXT NOT NULL,
        fecha_cambio TEXT NOT NULL,
        FOREIGN KEY (solicitud_id) REFERENCES solicitudes(id),
        FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
    );
    """

    with closing(db.conectar()) as conn:
        conn.executescript(script_tablas)

        existe_admin = conn.execute(
            "SELECT id FROM usuarios WHERE username = ?", ("admin1",)
        ).fetchone()

        if not existe_admin:
            conn.execute(
                """
                INSERT INTO usuarios (username, password_hash, nombre, rol, activo)
                VALUES (?, ?, ?, ?, 1)
                """,
                ("admin1", hashear_password("Admin1234!"), "Administrador General", "Administrador"),
            )
            conn.execute(
                """
                INSERT INTO usuarios (username, password_hash, nombre, rol, activo)
                VALUES (?, ?, ?, ?, 1)
                """,
                ("operador1", hashear_password("Oper1234!"), "Operador Soporte", "Operador"),
            )

            categorias_iniciales = [
                ("Redes", "Conectividad, Wi-Fi, VPN y cableado estructurado"),
                ("Hardware", "Equipos de escritorio, notebooks, impresoras y periféricos"),
                ("Software", "Sistemas operativos, licencias y aplicaciones internas"),
            ]
            conn.executemany(
                "INSERT INTO categorias (nombre, descripcion, activa) VALUES (?, ?, 1)",
                categorias_iniciales,
            )

            ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            conn.execute(
                """
                INSERT INTO solicitudes
                (solicitante, descripcion, categoria_id, fecha_creacion, prioridad, estado, responsable_id, activa)
                VALUES (?, ?, ?, ?, ?, ?, ?, 1)
                """,
                ("Camila Soto", "Sin acceso a VPN corporativa desde sucursal", 1, ahora, "Alta", "Pendiente", 2),
            )
            conn.execute(
                """
                INSERT INTO historial_solicitudes
                (solicitud_id, usuario_id, estado_anterior, estado_nuevo, comentario, fecha_cambio)
                VALUES (1, 1, NULL, 'Pendiente', 'Ticket registrado en carga inicial', ?)
                """,
                (ahora,),
            )

        conn.commit()
    print("Base de datos inicializada correctamente con datos ficticios de prueba.")


if __name__ == "__main__":
    inicializar_base_datos()
