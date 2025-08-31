import sqlite3
from typing import Dict, List, Optional


class Producto:
    """Clase que representa un producto en el inventario"""

    def __init__(self, id: int, nombre: str, cantidad: int, precio: float):
        self._id = id
        self._nombre = nombre
        self._cantidad = cantidad
        self._precio = precio

    # Getters y setters con validación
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

    def __str__(self) -> str:
        return f"ID: {self._id}, Nombre: {self._nombre}, Cantidad: {self._cantidad}, Precio: ${self._precio:.2f}"


class Inventario:
    """Clase que gestiona el inventario de productos"""

    def __init__(self, db_name: str = "inventario.db"):
        self._db_name = db_name
        self._productos: Dict[int, Producto] = {}  # Diccionario para búsqueda rápida por ID
        self._crear_tabla()
        self._cargar_inventario()

    def _crear_tabla(self):
        """Crea la tabla de productos en la base de datos si no existe"""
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
        """Carga todos los productos desde la base de datos al diccionario"""
        with sqlite3.connect(self._db_name) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, nombre, cantidad, precio FROM productos")
            for row in cursor.fetchall():
                id, nombre, cantidad, precio = row
                self._productos[id] = Producto(id, nombre, cantidad, precio)

    def añadir_producto(self, producto: Producto) -> bool:
        """Añade un nuevo producto al inventario"""
        if producto.get_id() in self._productos:
            return False  # El ID ya existe

        # Insertar en la base de datos
        with sqlite3.connect(self._db_name) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO productos (id, nombre, cantidad, precio) VALUES (?, ?, ?, ?)",
                (producto.get_id(), producto.get_nombre(), producto.get_cantidad(), producto.get_precio())
            )
            conn.commit()

        # Añadir al diccionario en memoria
        self._productos[producto.get_id()] = producto
        return True

    def eliminar_producto(self, id: int) -> bool:
        """Elimina un producto por ID"""
        if id not in self._productos:
            return False  # El ID no existe

        # Eliminar de la base de datos
        with sqlite3.connect(self._db_name) as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM productos WHERE id = ?", (id,))
            conn.commit()

        # Eliminar del diccionario en memoria
        del self._productos[id]
        return True

    def actualizar_producto(self, id: int, cantidad: Optional[int] = None, precio: Optional[float] = None) -> bool:
        """Actualiza la cantidad o precio de un producto"""
        if id not in self._productos:
            return False  # El ID no existe

        producto = self._productos[id]

        if cantidad is not None:
            producto.set_cantidad(cantidad)
        if precio is not None:
            producto.set_precio(precio)

        # Actualizar en la base de datos
        with sqlite3.connect(self._db_name) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE productos SET cantidad = ?, precio = ? WHERE id = ?",
                (producto.get_cantidad(), producto.get_precio(), id)
            )
            conn.commit()

        return True

    def buscar_por_nombre(self, nombre: str) -> List[Producto]:
        """Busca productos por nombre (búsqueda parcial case-insensitive)"""
        resultados = []
        nombre_lower = nombre.lower()

        # Usamos una lista para recorrer todos los productos y buscar coincidencias
        for producto in self._productos.values():
            if nombre_lower in producto.get_nombre().lower():
                resultados.append(producto)

        return resultados

    def mostrar_todos(self) -> List[Producto]:
        """Devuelve todos los productos del inventario"""
        return list(self._productos.values())


class LibreriaApp:
    """Clase principal que maneja la interfaz de usuario"""

    def __init__(self):
        self.inventario = Inventario()

    def mostrar_menu(self):
        """Muestra el menú principal"""
        print("\n--- Sistema de Gestión de Inventario - Librería ---")
        print("1. Añadir producto")
        print("2. Eliminar producto")
        print("3. Actualizar producto")
        print("4. Buscar producto por nombre")
        print("5. Mostrar todos los productos")
        print("6. Salir")

    def ejecutar(self):
        """Ejecuta la aplicación principal"""
        while True:
            self.mostrar_menu()
            opcion = input("Seleccione una opción: ")

            if opcion == "1":
                self.añadir_producto()
            elif opcion == "2":
                self.eliminar_producto()
            elif opcion == "3":
                self.actualizar_producto()
            elif opcion == "4":
                self.buscar_producto()
            elif opcion == "5":
                self.mostrar_productos()
            elif opcion == "6":
                print("¡Gracias por usar el sistema!")
                break
            else:
                print("Opción no válida. Intente nuevamente.")

    def añadir_producto(self):
        """Maneja la adición de nuevos productos"""
        try:
            id = int(input("ID del producto: "))
            nombre = input("Nombre: ")
            cantidad = int(input("Cantidad: "))
            precio = float(input("Precio: "))

            producto = Producto(id, nombre, cantidad, precio)

            if self.inventario.añadir_producto(producto):
                print("Producto añadido exitosamente.")
            else:
                print("Error: Ya existe un producto con ese ID.")

        except ValueError as e:
            print(f"Error: {e}. Asegúrese de ingresar valores válidos.")

    def eliminar_producto(self):
        """Maneja la eliminación de productos"""
        try:
            id = int(input("ID del producto a eliminar: "))

            if self.inventario.eliminar_producto(id):
                print("Producto eliminado exitosamente.")
            else:
                print("Error: No existe un producto con ese ID.")

        except ValueError:
            print("Error: Ingrese un ID válido (número entero).")

    def actualizar_producto(self):
        """Maneja la actualización de productos"""
        try:
            id = int(input("ID del producto a actualizar: "))

            # Verificar si el producto existe
            productos = self.inventario.buscar_por_id(id)
            if not productos:
                print("Error: No existe un producto con ese ID.")
                return

            print("Deje en blanco los campos que no desea actualizar.")
            cantidad_str = input("Nueva cantidad: ")
            precio_str = input("Nuevo precio: ")

            cantidad = int(cantidad_str) if cantidad_str.strip() else None
            precio = float(precio_str) if precio_str.strip() else None

            if self.inventario.actualizar_producto(id, cantidad, precio):
                print("Producto actualizado exitosamente.")
            else:
                print("Error: No se pudo actualizar el producto.")

        except ValueError:
            print("Error: Ingrese valores válidos.")

    def buscar_producto(self):
        """Maneja la búsqueda de productos por nombre"""
        nombre = input("Nombre del producto a buscar: ")
        resultados = self.inventario.buscar_por_nombre(nombre)

        if resultados:
            print("\nProductos encontrados:")
            for producto in resultados:
                print(producto)
        else:
            print("No se encontraron productos con ese nombre.")

    def mostrar_productos(self):
        """Muestra todos los productos del inventario"""
        productos = self.inventario.mostrar_todos()

        if productos:
            print("\nTodos los productos en inventario:")
            for producto in productos:
                print(producto)
        else:
            print("El inventario está vacío.")

    def buscar_por_id(self, id: int) -> List[Producto]:
        """Método auxiliar para buscar producto por ID"""
        producto = self.inventario._productos.get(id)
        return [producto] if producto else []


# Punto de entrada del programa
if __name__ == "__main__":
    app = LibreriaApp()
    app.ejecutar()