import gc
import os
import sqlite3
import tempfile
import unittest
from contextlib import closing
from datetime import datetime

from dao.categoria_dao import CategoriaDAO
from dao.historial_dao import HistorialDAO
from dao.reporte_dao import ReporteDAO
from dao.solicitud_dao import SolicitudDAO
from dao.usuario_dao import UsuarioDAO
from database.connection import DatabaseConnection
from services.auth_service import AuthService
from services.categoria_service import CategoriaService
from services.reporte_service import ReporteService
from services.solicitud_service import SolicitudService
from services.usuario_service import UsuarioService
from utils.exceptions import (
    AuthError,
    PermisoError,
    RegistroNoEncontradoError,
    TransicionEstadoError,
    ValidacionError,
)
from utils.security import hashear_password, verificar_password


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
    """Suite integrada de 18 pruebas automatizadas QA (funcionales, seguridad y persistencia)."""

    def setUp(self) -> None:
        fd, self.temp_db_path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        self._conexiones_db: list[_TestDatabaseConnection] = []

        self.db = _TestDatabaseConnection(self.temp_db_path)
        self._conexiones_db.append(self.db)
        self._preparar_esquema_y_datos()

        self.auth_service = AuthService(self.db)
        self.usuario_dao = UsuarioDAO(self.db)
        self.categoria_dao = CategoriaDAO(self.db)
        self.solicitud_dao = SolicitudDAO(self.db)
        self.historial_dao = HistorialDAO(self.db)
        self.reporte_dao = ReporteDAO(self.db)

        self.usuario_service = UsuarioService(self.usuario_dao, self.auth_service)
        self.categoria_service = CategoriaService(self.categoria_dao, self.auth_service)
        self.solicitud_service = SolicitudService(
            self.solicitud_dao, self.historial_dao, self.usuario_dao, self.auth_service
        )
        self.reporte_service = ReporteService(self.reporte_dao, self.auth_service)

    def _preparar_esquema_y_datos(self) -> None:
        script = """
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
        with closing(self.db.conectar()) as conn:
            conn.executescript(script)
            conn.execute(
                "INSERT INTO usuarios (username, password_hash, nombre, rol, activo) VALUES (?, ?, ?, ?, 1)",
                ("admin1", hashear_password("Admin1234!"), "Admin Prueba", "Administrador"),
            )
            conn.execute(
                "INSERT INTO usuarios (username, password_hash, nombre, rol, activo) VALUES (?, ?, ?, ?, 1)",
                ("operador1", hashear_password("Oper1234!"), "Operador Prueba", "Operador"),
            )
            conn.execute(
                "INSERT INTO usuarios (username, password_hash, nombre, rol, activo) VALUES (?, ?, ?, ?, 0)",
                ("inactivo1", hashear_password("Inac1234!"), "Usuario Inactivo", "Operador"),
            )
            conn.execute(
                "INSERT INTO categorias (nombre, descripcion, activa) VALUES (?, ?, 1)",
                ("Redes", "Conectividad y VPN"),
            )
            conn.execute(
                "INSERT INTO categorias (nombre, descripcion, activa) VALUES (?, ?, 0)",
                ("Legacy", "Categoría inactiva"),
            )
            ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            conn.execute(
                """
                INSERT INTO solicitudes
                (solicitante, descripcion, categoria_id, fecha_creacion, prioridad, estado, responsable_id, activa)
                VALUES (?, ?, 1, ?, 'Alta', 'Pendiente', 2, 1)
                """,
                ("Camila Soto", "Falla de VPN corporativa", ahora),
            )
            conn.commit()

    def tearDown(self) -> None:
        self.auth_service = None
        self.usuario_service = None
        self.categoria_service = None
        self.solicitud_service = None
        self.reporte_service = None
        self.usuario_dao = None
        self.categoria_dao = None
        self.solicitud_dao = None
        self.historial_dao = None
        self.reporte_dao = None

        for db in self._conexiones_db:
            db.cerrar_todas()
        self._conexiones_db.clear()
        self.db = None

        gc.collect()
        if os.path.exists(self.temp_db_path):
            os.remove(self.temp_db_path)

    # --- Pruebas de main (usuarios y solicitudes) ---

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

    # --- Pruebas de feat/categorias-reportes ---

    def test_cp01_login_exitoso_administrador(self) -> None:
        usuario = self.auth_service.iniciar_sesion("admin1", "Admin1234!")
        self.assertEqual(usuario.username, "admin1")
        self.assertTrue(usuario.es_administrador())

    def test_cp02_login_credenciales_invalidas(self) -> None:
        with self.assertRaises(AuthError):
            self.auth_service.iniciar_sesion("admin1", "ClaveIncorrecta99")

    def test_cp03_login_usuario_desactivado_bloqueado(self) -> None:
        with self.assertRaises(AuthError):
            self.auth_service.iniciar_sesion("inactivo1", "Inac1234!")

    def test_cp04_autorizacion_operador_denegada_en_categorias(self) -> None:
        self.auth_service.iniciar_sesion("operador1", "Oper1234!")
        with self.assertRaises(PermisoError):
            self.categoria_service.registrar_categoria("Hardware", "Equipos y monitores")

    def test_cp05_crud_categoria_exitoso_administrador(self) -> None:
        self.auth_service.iniciar_sesion("admin1", "Admin1234!")
        creada = self.categoria_service.registrar_categoria("Software", "Licencias y ERP")
        self.assertIsNotNone(creada.id)

        modificada = self.categoria_service.modificar_categoria(
            creada.id, "Software Corporativo", "Aplicaciones internas y ERP"
        )
        self.assertEqual(modificada.nombre, "Software Corporativo")

        self.categoria_service.desactivar_categoria(creada.id)
        activas = self.categoria_service.listar_categorias(solo_activas=True)
        self.assertTrue(all(c.id != creada.id for c in activas))

    def test_cp06_validacion_categoria_duplicada_y_vacia(self) -> None:
        self.auth_service.iniciar_sesion("admin1", "Admin1234!")
        with self.assertRaises(ValidacionError):
            self.categoria_service.registrar_categoria("redes", "Duplicada sin importar mayúsculas")
        with self.assertRaises(ValidacionError):
            self.categoria_service.registrar_categoria("  ", "Descripción válida")

    def test_cp07_seguridad_hashing_e_inyeccion_sql(self) -> None:
        hash_generado = hashear_password("Secreta123!")
        self.assertNotEqual(hash_generado, "Secreta123!")
        self.assertTrue(verificar_password("Secreta123!", hash_generado))

        with self.assertRaises(AuthError):
            self.auth_service.iniciar_sesion("admin1' OR '1'='1", "cualquiera")

    def test_cp08_reporte_busqueda_por_id_exitosa_y_no_encontrada(self) -> None:
        self.auth_service.iniciar_sesion("operador1", "Oper1234!")
        solicitud = self.reporte_service.buscar_por_id(1)
        self.assertEqual(solicitud["solicitante"], "Camila Soto")

        with self.assertRaises(RegistroNoEncontradoError):
            self.reporte_service.buscar_por_id(999)

    def test_cp09_reporte_pendientes_y_resumen_por_estado(self) -> None:
        self.auth_service.iniciar_sesion("operador1", "Oper1234!")
        pendientes = self.reporte_service.listar_pendientes()
        self.assertEqual(len(pendientes), 1)

        resumen = self.reporte_service.obtener_resumen_estados()
        self.assertEqual(resumen["Pendiente"], 1)
        self.assertEqual(resumen["Cerrada"], 0)

    def test_cp10_persistencia_tras_reinicio_de_conexion(self) -> None:
        self.auth_service.iniciar_sesion("admin1", "Admin1234!")
        self.categoria_service.registrar_categoria("Accesos", "Cuentas Active Directory")
        self.auth_service.cerrar_sesion()

        # Simula cerrar el sistema y abrir una nueva instancia apuntando al mismo archivo .db
        nueva_db = _TestDatabaseConnection(self.temp_db_path)
        self._conexiones_db.append(nueva_db)
        nuevo_auth = AuthService(nueva_db)
        nuevo_auth.iniciar_sesion("operador1", "Oper1234!")
        nuevo_cat_service = CategoriaService(CategoriaDAO(nueva_db), nuevo_auth)

        categorias = nuevo_cat_service.listar_categorias(solo_activas=True)
        nombres = [c.nombre for c in categorias]
        self.assertIn("Accesos", nombres)


if __name__ == "__main__":
    unittest.main(verbosity=2)
