import sqlite3
from typing import Dict, List, Optional

class Producto:
    def __init__(self, id: int, nombre: str, cantidad: int, precio: float):
        self._id = id
        self._nombre = nombre
        self._cantidad = cantidad
        self._precio = precio

    def get_id(self) -> int:
        return self._id
    def get_nombre(self) -> str:
        return self._nombre
    def set_nombre(self, nombre: str):
        if not nombre.strip():
            raise ValueError("El nombre no puede estar vacío")
        self._nombre = nombre
    def get_cantidad(self) -> int:
        return self._cantidad
    def set_cantidad(self, cantidad: int):
        if cantidad < 0:
            raise ValueError("La cantidad no puede ser negativa")
        self._cantidad = cantidad
    def get_precio(self) -> float:
        return self._precio
    def set_precio(self, precio: float):
        if precio <= 0:
            raise ValueError("El precio debe ser mayor a cero")
        self._precio = precio
    def __str__(self):
        return f"ID: {self._id}, Nombre: {self._nombre}, Cantidad: {self._cantidad}, Precio: ${self._precio:.2f}"

class Inventario:
    def __init__(self, db_name: str = "inventario.db"):
        self._db_name = db_name
        self._productos: Dict[int, Producto] = {}
        self._crear_tabla()
        self._cargar_inventario()

    def _crear_tabla(self):
        with sqlite3.connect(self._db_name) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS productos (
                    id INTEGER PRIMARY KEY,
                    nombre TEXT NOT NULL,
                    cantidad INTEGER NOT NULL,
                    precio REAL NOT NULL
                )
            ''')
            conn.commit()

    def _cargar_inventario(self):
        with sqlite3.connect(self._db_name) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, nombre, cantidad, precio FROM productos")
            for row in cursor.fetchall():
                id, nombre, cantidad, precio = row
                self._productos[id] = Producto(id, nombre, cantidad, precio)

    def añadir_producto(self, producto: Producto) -> bool:
        if producto.get_id() in self._productos:
            return False
        with sqlite3.connect(self._db_name) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO productos (id, nombre, cantidad, precio) VALUES (?, ?, ?, ?)",
                (producto.get_id(), producto.get_nombre(), producto.get_cantidad(), producto.get_precio())
            )
            conn.commit()
        self._productos[producto.get_id()] = producto
        return True

    def eliminar_producto(self, id: int) -> bool:
        if id not in self._productos:
            return False
        with sqlite3.connect(self._db_name) as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM productos WHERE id = ?", (id,))
            conn.commit()
        del self._productos[id]
        return True

    def actualizar_producto(self, id: int, cantidad: Optional[int] = None, precio: Optional[float] = None) -> bool:
        if id not in self._productos:
            return False
        producto = self._productos[id]
        if cantidad is not None:
            producto.set_cantidad(cantidad)
        if precio is not None:
            producto.set_precio(precio)
        with sqlite3.connect(self._db_name) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE productos SET cantidad = ?, precio = ? WHERE id = ?",
                (producto.get_cantidad(), producto.get_precio(), id)
            )
            conn.commit()
        return True

    def buscar_por_nombre(self, nombre: str) -> List[Producto]:
        nombre_lower = nombre.lower()
        return [p for p in self._productos.values() if nombre_lower in p.get_nombre().lower()]

    def mostrar_todos(self) -> List[Producto]:
        return list(self._productos.values())
