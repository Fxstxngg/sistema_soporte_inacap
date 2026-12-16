import gc
import os
import sqlite3
import tempfile
import unittest
from dao.historial_dao import HistorialDAO
from dao.solicitud_dao import SolicitudDAO
from dao.usuario_dao import UsuarioDAO
from database.connection import DatabaseConnection
from services.auth_service import AuthService
from services.solicitud_service import SolicitudService
from services.usuario_service import UsuarioService
from utils.exceptions import (
    AuthError,
    PermisoError,
    RegistroNoEncontradoError,
    TransicionEstadoError,
    ValidacionError,
)
from utils.security import hashear_password


class _TestDatabaseConnection(DatabaseConnection):
    """Subclase solo para pruebas: rastrea conexiones SQLite para cerrarlas en Windows."""

    def __init__(self, db_path: str) -> None:
        super().__init__(db_path)
        self._conexiones: list[sqlite3.Connection] = []

    def conectar(self) -> sqlite3.Connection:
        conn = super().conectar()
        self._conexiones.append(conn)
        return conn

    def cerrar_todas(self) -> None:
        for conn in self._conexiones:
            try:
                conn.close()
            except sqlite3.Error:
                pass
        self._conexiones.clear()


class TestSistemaSoporte(unittest.TestCase):
    """Suite de pruebas automatizadas QA (casos de éxito y error)."""

    def setUp(self) -> None:
        fd, self.temp_db_path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        self._conexiones_db: list[_TestDatabaseConnection] = []

        self.db = _TestDatabaseConnection(self.temp_db_path)
        self._conexiones_db.append(self.db)

        with self.db.conectar() as conn:
            conn.executescript(
                """
                CREATE TABLE usuarios (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    nombre TEXT NOT NULL,
                    rol TEXT NOT NULL CHECK (rol IN ('Administrador', 'Operador')),
                    activo INTEGER NOT NULL DEFAULT 1 CHECK (activo IN (0, 1))
                );

                CREATE TABLE categorias (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL UNIQUE,
                    descripcion TEXT NOT NULL,
                    activa INTEGER NOT NULL DEFAULT 1 CHECK (activa IN (0, 1))
                );

                CREATE TABLE solicitudes (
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

                CREATE TABLE historial_solicitudes (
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
            )
            conn.execute(
                "INSERT INTO usuarios (username, password_hash, nombre, rol, activo) VALUES (?, ?, ?, ?, 1)",
                ("admin1", hashear_password("Admin1234!"), "Admin Prueba", "Administrador"),
            )
            conn.execute(
                "INSERT INTO usuarios (username, password_hash, nombre, rol, activo) VALUES (?, ?, ?, ?, 1)",
                ("operador1", hashear_password("Oper1234!"), "Operador Prueba", "Operador"),
            )
            conn.execute(
                "INSERT INTO categorias (nombre, descripcion, activa) VALUES (?, ?, 1)",
                ("Redes", "Conectividad y VPN"),
            )
            conn.execute(
                "INSERT INTO categorias (nombre, descripcion, activa) VALUES (?, ?, 0)",
                ("Legacy", "Categoría inactiva"),
            )
            conn.commit()

        self.auth_service = AuthService(self.db)
        self.usuario_dao = UsuarioDAO(self.db)
        self.solicitud_dao = SolicitudDAO(self.db)
        self.historial_dao = HistorialDAO(self.db)

        self.usuario_service = UsuarioService(self.usuario_dao, self.auth_service)
        self.solicitud_service = SolicitudService(
            self.solicitud_dao, self.historial_dao, self.usuario_dao, self.auth_service
        )

    def tearDown(self) -> None:
        self.auth_service = None
        self.usuario_service = None
        self.solicitud_service = None
        self.usuario_dao = None
        self.solicitud_dao = None
        self.historial_dao = None

        for db in self._conexiones_db:
            db.cerrar_todas()
        self._conexiones_db.clear()
        self.db = None

        gc.collect()
        if os.path.exists(self.temp_db_path):
            os.remove(self.temp_db_path)

    def test_cp01_login_exitoso_y_fallido(self) -> None:
        usuario = self.auth_service.iniciar_sesion("admin1", "Admin1234!")
        self.assertEqual(usuario.rol, "Administrador")
        self.auth_service.cerrar_sesion()

        with self.assertRaises(AuthError):
            self.auth_service.iniciar_sesion("admin1", "ClaveIncorrecta")

    def test_cp02_bloqueo_permisos_operador_en_usuarios(self) -> None:
        self.auth_service.iniciar_sesion("operador1", "Oper1234!")
        with self.assertRaises(PermisoError):
            self.usuario_service.listar_usuarios()
        with self.assertRaises(PermisoError):
            self.usuario_service.registrar_usuario("nuevo1", "Clave123!", "Nuevo User", "Operador")

    def test_cp03_crud_y_desactivacion_logica_usuario(self) -> None:
        self.auth_service.iniciar_sesion("admin1", "Admin1234!")
        creado = self.usuario_service.registrar_usuario("tecnico2", "Clave123!", "Ana Ruiz", "Operador")
        self.assertIsNotNone(creado.id)

        modificado = self.usuario_service.modificar_usuario(creado.id, "Ana Ruiz Soto", "Administrador")
        self.assertEqual(modificado.nombre, "Ana Ruiz Soto")
        self.assertEqual(modificado.rol, "Administrador")

        desactivado = self.usuario_service.desactivar_usuario(creado.id)
        self.assertFalse(desactivado.activo)

        self.auth_service.cerrar_sesion()
        with self.assertRaises(AuthError):
            self.auth_service.iniciar_sesion("tecnico2", "Clave123!")

    def test_cp04_registro_solicitud_y_validacion_categoria_inactiva(self) -> None:
        self.auth_service.iniciar_sesion("operador1", "Oper1234!")
        ticket = self.solicitud_service.registrar_solicitud(
            "Carlos Pérez", "No conecta a la impresora de red", 1, "Alta", 2
        )
        self.assertEqual(ticket.estado, "Pendiente")

        with self.assertRaises(ValidacionError):
            self.solicitud_service.registrar_solicitud(
                "Carlos Pérez", "Falla sistema antiguo", 2, "Media", 2
            )

    def test_cp05_flujo_estados_y_bloqueo_transicion_invalida(self) -> None:
        self.auth_service.iniciar_sesion("operador1", "Oper1234!")
        ticket = self.solicitud_service.registrar_solicitud(
            "Lucía Gómez", "Error en acceso VPN corporativa", 1, "Crítica", 2
        )

        # Salto ilegal: Pendiente -> Cerrada debe fallar
        with self.assertRaises(TransicionEstadoError):
            self.solicitud_service.cambiar_estado(ticket.id, "Cerrada", "Intento de cierre directo")

        # Flujo válido completo: Pendiente -> En proceso -> Resuelta -> Cerrada
        t1 = self.solicitud_service.cambiar_estado(ticket.id, "En proceso", "Revisando túnel VPN")
        self.assertEqual(t1.estado, "En proceso")
        t2 = self.solicitud_service.cambiar_estado(ticket.id, "Resuelta", "Certificado renovado")
        self.assertEqual(t2.estado, "Resuelta")
        t3 = self.solicitud_service.cambiar_estado(ticket.id, "Cerrada", "Confirmado por usuario")
        self.assertEqual(t3.estado, "Cerrada")

        historial = self.solicitud_service.consultar_historial(ticket.id)
        self.assertEqual(len(historial), 4)

    def test_cp06_cancelacion_logica_solicitud(self) -> None:
        self.auth_service.iniciar_sesion("operador1", "Oper1234!")
        ticket = self.solicitud_service.registrar_solicitud(
            "Pedro Silva", "Ticket duplicado de prueba", 1, "Baja", None
        )
        self.assertTrue(self.solicitud_service.cancelar_solicitud(ticket.id, "Solicitud duplicada"))

        with self.assertRaises(RegistroNoEncontradoError):
            self.solicitud_service.consultar_solicitud(ticket.id, incluir_canceladas=False)

    def test_cp07_proteccion_sql_injection_y_campos_vacios(self) -> None:
        self.auth_service.iniciar_sesion("operador1", "Oper1234!")
        payload_sqli = "'; DROP TABLE solicitudes; --"
        ticket = self.solicitud_service.registrar_solicitud(
            payload_sqli, "Prueba de inyección SQL parametrizada", 1, "Media", None
        )
        recuperado = self.solicitud_service.consultar_solicitud(ticket.id)
        self.assertEqual(recuperado.solicitante, payload_sqli)

        with self.assertRaises(ValidacionError):
            self.solicitud_service.registrar_solicitud("   ", "Descripción válida", 1, "Media", None)

    def test_cp08_persistencia_tras_reinicio_de_servicios(self) -> None:
        self.auth_service.iniciar_sesion("operador1", "Oper1234!")
        ticket = self.solicitud_service.registrar_solicitud(
            "Marta Díaz", "Validar persistencia en disco SQLite", 1, "Alta", 2
        )
        self.auth_service.cerrar_sesion()

        # Simula cerrar el programa y volver a abrir con nuevas instancias
        nueva_db = _TestDatabaseConnection(self.temp_db_path)
        self._conexiones_db.append(nueva_db)
        nuevo_auth = AuthService(nueva_db)
        nuevo_auth.iniciar_sesion("admin1", "Admin1234!")
        nuevo_servicio = SolicitudService(
            SolicitudDAO(nueva_db),
            HistorialDAO(nueva_db),
            UsuarioDAO(nueva_db),
            nuevo_auth,
        )
        persistida = nuevo_servicio.consultar_solicitud(ticket.id)
        self.assertEqual(persistida.solicitante, "Marta Díaz")
        self.assertEqual(persistida.estado, "Pendiente")


if __name__ == "__main__":
    unittest.main()