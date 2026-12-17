from __future__ import annotations
from database.connection import DatabaseConnection
from models.categoria import Categoria


class CategoriaDAO:
    """Acceso a datos SQL parametrizado para la entidad Categoria."""

    def __init__(self, db: DatabaseConnection) -> None:
        self._db = db

    def listar(self, solo_activas: bool = True) -> list[Categoria]:
        if solo_activas:
            filas = self._db.ejecutar_consulta(
                "SELECT id, nombre, descripcion, activa FROM categorias WHERE activa = 1 ORDER BY id ASC"
            )
        else:
            filas = self._db.ejecutar_consulta(
                "SELECT id, nombre, descripcion, activa FROM categorias ORDER BY id ASC"
            )
        return [
            Categoria(
                id=fila["id"],
                nombre=fila["nombre"],
                descripcion=fila["descripcion"],
                activa=bool(fila["activa"]),
            )
            for fila in filas
        ]

    def obtener_por_id(self, categoria_id: int) -> Categoria | None:
        filas = self._db.ejecutar_consulta(
            "SELECT id, nombre, descripcion, activa FROM categorias WHERE id = ?",
            (categoria_id,),
        )
        if not filas:
            return None
        fila = filas[0]
        return Categoria(
            id=fila["id"],
            nombre=fila["nombre"],
            descripcion=fila["descripcion"],
            activa=bool(fila["activa"]),
        )

    def existe_nombre(self, nombre: str, excluir_id: int | None = None) -> bool:
        if excluir_id is not None:
            filas = self._db.ejecutar_consulta(
                "SELECT id FROM categorias WHERE LOWER(nombre) = LOWER(?) AND id != ?",
                (nombre.strip(), excluir_id),
            )
        else:
            filas = self._db.ejecutar_consulta(
                "SELECT id FROM categorias WHERE LOWER(nombre) = LOWER(?)",
                (nombre.strip(),),
            )
        return len(filas) > 0

    def crear(self, categoria: Categoria) -> int:
        return self._db.ejecutar_comando(
            "INSERT INTO categorias (nombre, descripcion, activa) VALUES (?, ?, 1)",
            (categoria.nombre, categoria.descripcion),
        )

    def actualizar(self, categoria: Categoria) -> bool:
        self._db.ejecutar_comando(
            "UPDATE categorias SET nombre = ?, descripcion = ? WHERE id = ?",
            (categoria.nombre, categoria.descripcion, categoria.id),
        )
        return True

    def cambiar_estado_activo(self, categoria_id: int, activa: bool) -> bool:
        valor_activo = 1 if activa else 0
        self._db.ejecutar_comando(
            "UPDATE categorias SET activa = ? WHERE id = ?",
            (valor_activo, categoria_id),
        )
        return True
