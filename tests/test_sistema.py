import os
import tempfile
import unittest
from datetime import datetime

from dao.categoria_dao import CategoriaDAO
from dao.reporte_dao import ReporteDAO
from database.connection import DatabaseConnection
from services.auth_service import AuthService
from services.categoria_service import CategoriaService
from services.reporte_service import ReporteService
from utils.exceptions import (
    AuthError,
    PermisoError,
    RegistroNoEncontradoError,
    ValidacionError,
)
from utils.security import hashear_password, verificar_password
from contextlib import closing


class TestSistemaSoporte(unittest.TestCase):
    """Suite de 10 casos de prueba funcionales y de seguridad del sistema."""

    def setUp(self) -> None:
        fd, self.temp_db_path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        self.db = DatabaseConnection(self.temp_db_path)
        self._preparar_esquema_y_datos()

        self.auth_service = AuthService(self.db)
        self.categoria_dao = CategoriaDAO(self.db)
        self.categoria_service = CategoriaService(self.categoria_dao, self.auth_service)
        self.reporte_dao = ReporteDAO(self.db)
        self.reporte_service = ReporteService(self.reporte_dao, self.auth_service)

    def tearDown(self) -> None:
        if os.path.exists(self.temp_db_path):
            os.remove(self.temp_db_path)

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
        """
        with closing(self.db.conectar()) as conn:
            conn.executescript(script)
            conn.execute(
                "INSERT INTO usuarios (username, password_hash, nombre, rol, activo) VALUES (?, ?, ?, ?, 1)",
                ("admin1", hashear_password("Admin1234!"), "Admin Test", "Administrador"),
            )
            conn.execute(
                "INSERT INTO usuarios (username, password_hash, nombre, rol, activo) VALUES (?, ?, ?, ?, 1)",
                ("operador1", hashear_password("Oper1234!"), "Operador Test", "Operador"),
            )
            conn.execute(
                "INSERT INTO usuarios (username, password_hash, nombre, rol, activo) VALUES (?, ?, ?, ?, 0)",
                ("inactivo1", hashear_password("Inac1234!"), "Usuario Inactivo", "Operador"),
            )
            conn.execute(
                "INSERT INTO categorias (nombre, descripcion, activa) VALUES (?, ?, 1)",
                ("Redes", "Conectividad y VPN"),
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
        nueva_db = DatabaseConnection(self.temp_db_path)
        nuevo_auth = AuthService(nueva_db)
        nuevo_auth.iniciar_sesion("operador1", "Oper1234!")
        nuevo_cat_service = CategoriaService(CategoriaDAO(nueva_db), nuevo_auth)

        categorias = nuevo_cat_service.listar_categorias(solo_activas=True)
        nombres = [c.nombre for c in categorias]
        self.assertIn("Accesos", nombres)


if __name__ == "__main__":
    unittest.main(verbosity=2)
