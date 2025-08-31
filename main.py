import sqlite3
from typing import Dict, List, Optional
import os
import re


class Producto:
    """Clase que representa un producto en el inventario"""

    def __init__(self, id: int, nombre: str, cantidad: int, precio: float):
        # Inicialización de atributos privados del producto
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
        # Validación: el nombre no puede estar vacío
        if not nombre.strip():
            raise ValueError("El nombre no puede estar vacío")
        self._nombre = nombre

    def get_cantidad(self) -> int:
        return self._cantidad

    def set_cantidad(self, cantidad: int):
        # Validación: la cantidad no puede ser negativa
        if cantidad < 0:
            raise ValueError("La cantidad no puede ser negativa")
        self._cantidad = cantidad

    def get_precio(self) -> float:
        return self._precio

    def set_precio(self, precio: float):
        # Validación: el precio debe ser mayor a cero
        if precio <= 0:
            raise ValueError("El precio debe ser mayor a cero")
        self._precio = precio

    def __str__(self) -> str:
        # Representación en string del producto
        return f"ID: {self._id}, Nombre: {self._nombre}, Cantidad: {self._cantidad}, Precio: ${self._precio:.2f}"


class Inventario:
    """Clase que gestiona el inventario de productos"""

    def __init__(self, db_name: str = "inventario.db"):
        # Inicialización con nombre de base de datos y diccionario para productos
        self._db_name = db_name
        self._productos: Dict[int, Producto] = {}  # Diccionario para búsqueda rápida por ID
        self._crear_tabla()
        self._cargar_inventario()

    def _crear_tabla(self):
        """Crea la tabla de productos en la base de datos si no existe"""
        with sqlite3.connect(self._db_name) as conn:
            cursor = conn.cursor()
            # SQL para crear la tabla productos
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
            # Consulta para obtener todos los productos
            cursor.execute("SELECT id, nombre, cantidad, precio FROM productos")
            for row in cursor.fetchall():
                # Crear objetos Producto a partir de los datos de la BD
                id, nombre, cantidad, precio = row
                self._productos[id] = Producto(id, nombre, cantidad, precio)

    def añadir_producto(self, producto: Producto) -> bool:
        """Añade un nuevo producto al inventario"""
        if producto.get_id() in self._productos:
            return False  # El ID ya existe

        # Insertar en la base de datos
        with sqlite3.connect(self._db_name) as conn:
            cursor = conn.cursor()
            # SQL para insertar nuevo producto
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
            # SQL para eliminar producto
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

        # Actualizar cantidad si se proporciona
        if cantidad is not None:
            producto.set_cantidad(cantidad)
        # Actualizar precio si se proporciona
        if precio is not None:
            producto.set_precio(precio)

        # Actualizar en la base de datos
        with sqlite3.connect(self._db_name) as conn:
            cursor = conn.cursor()
            # SQL para actualizar producto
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

        # Búsqueda en todos los productos
        for producto in self._productos.values():
            if nombre_lower in producto.get_nombre().lower():
                resultados.append(producto)

        return resultados

    def mostrar_todos(self) -> List[Producto]:
        """Devuelve todos los productos del inventario"""
        return list(self._productos.values())

    def buscar_por_id(self, id: int) -> Optional[Producto]:
        """Busca un producto por ID"""
        return self._productos.get(id)


class LibreriaApp:
    """Clase principal que maneja la interfaz de usuario"""

    def __init__(self):
        self.inventario = Inventario()

    def mostrar_menu(self):
        """Muestra el menú principal con formato atractivo"""
        os.system('cls' if os.name == 'nt' else 'clear')
        print("=" * 60)
        print("            SISTEMA DE GESTIÓN DE INVENTARIO")
        print("                     LIBRERÍA LIBROMAX")
        print("=" * 60)
        print("💼 1. Añadir producto")
        print("🗑️  2. Eliminar producto")
        print("✏️  3. Actualizar producto")
        print("🔍 4. Buscar producto por nombre")
        print("📋 5. Mostrar todos los productos")
        print("❌ 6. Salir")
        print("=" * 60)

    def ejecutar(self):
        """Ejecuta la aplicación principal"""
        while True:
            self.mostrar_menu()
            opcion = input("👉 Seleccione una opción (1-6): ")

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
                print("\n¡Gracias por usar el sistema! 👋")
                break
            else:
                print("\n❌ Opción no válida. Intente nuevamente.")
                input("Presione Enter para continuar...")

    def mostrar_encabezado(self, titulo):
        """Muestra un encabezado para cada sección"""
        os.system('cls' if os.name == 'nt' else 'clear')
        print("=" * 60)
        print(f"           {titulo}")
        print("=" * 60)

    def añadir_producto(self):
        """Maneja la adición de nuevos productos"""
        self.mostrar_encabezado("AÑADIR NUEVO PRODUCTO")
        try:
            id = int(input("📝 ID del producto: "))
            nombre = input("📝 Nombre: ")
            cantidad = int(input("📝 Cantidad: "))
            precio = float(input("📝 Precio: $"))

            producto = Producto(id, nombre, cantidad, precio)

            if self.inventario.añadir_producto(producto):
                print(f"\n✅ Producto '{nombre}' añadido exitosamente.")
            else:
                print(f"\n❌ Error: Ya existe un producto con el ID {id}.")

        except ValueError as e:
            print(f"\n❌ Error: {e}. Asegúrese de ingresar valores válidos.")

        input("\nPresione Enter para continuar...")

    def eliminar_producto(self):
        """Maneja la eliminación de productos"""
        self.mostrar_encabezado("ELIMINAR PRODUCTO")
        try:
            id = int(input("📝 ID del producto a eliminar: "))

            # Buscar producto para mostrar información antes de eliminar
            producto = self.inventario.buscar_por_id(id)
            if producto:
                print(f"\n📋 Producto encontrado: {producto}")
                confirmar = input("\n¿Está seguro de que desea eliminar este producto? (s/n): ").lower()

                if confirmar == 's':
                    if self.inventario.eliminar_producto(id):
                        print(f"\n✅ Producto eliminado exitosamente.")
                    else:
                        print(f"\n❌ Error al eliminar el producto.")
                else:
                    print("\nOperación cancelada.")
            else:
                print(f"\n❌ Error: No existe un producto con el ID {id}.")

        except ValueError:
            print("\n❌ Error: Ingrese un ID válido (número entero).")

        input("\nPresione Enter para continuar...")

    def actualizar_producto(self):
        """Maneja la actualización de productos"""
        self.mostrar_encabezado("ACTUALIZAR PRODUCTO")
        try:
            id = int(input("📝 ID del producto a actualizar: "))

            # Verificar si el producto existe
            producto = self.inventario.buscar_por_id(id)
            if not producto:
                print(f"\n❌ Error: No existe un producto con el ID {id}.")
                input("\nPresione Enter para continuar...")
                return

            print(f"\n📋 Producto actual: {producto}")
            print("\n💡 Deje en blanco los campos que no desea actualizar.")

            cantidad_str = input("🔄 Nueva cantidad: ")
            precio_str = input("🔄 Nuevo precio: $")

            cantidad = int(cantidad_str) if cantidad_str.strip() else None
            precio = float(precio_str) if precio_str.strip() else None

            if self.inventario.actualizar_producto(id, cantidad, precio):
                print("\n✅ Producto actualizado exitosamente.")
            else:
                print("\n❌ Error: No se pudo actualizar el producto.")

        except ValueError as e:
            print(f"\n❌ Error: {e}. Ingrese valores válidos.")

        input("\nPresione Enter para continuar...")

    def buscar_producto(self):
        """Maneja la búsqueda de productos por nombre"""
        self.mostrar_encabezado("BUSCAR PRODUCTO POR NOMBRE")
        nombre = input("🔍 Ingrese el nombre o parte del nombre a buscar: ")
        resultados = self.inventario.buscar_por_nombre(nombre)

        if resultados:
            print(f"\n✅ Se encontraron {len(resultados)} producto(s):")
            print("-" * 60)
            for producto in resultados:
                print(f"   📚 {producto}")
        else:
            print("\n❌ No se encontraron productos con ese nombre.")

        input("\nPresione Enter para continuar...")

    def mostrar_productos(self):
        """Muestra todos los productos del inventario"""
        self.mostrar_encabezado("TODOS LOS PRODUCTOS EN INVENTARIO")
        productos = self.inventario.mostrar_todos()

        if productos:
            print(f"📊 Total de productos: {len(productos)}")
            print("-" * 60)
            for producto in productos:
                print(f"   📦 {producto}")

            # Calcular estadísticas
            total_valor = sum(p.get_cantidad() * p.get_precio() for p in productos)
            total_items = sum(p.get_cantidad() for p in productos)
            print("-" * 60)
            print(f"   💰 Valor total del inventario: ${total_valor:.2f}")
            print(f"   📦 Total de items en stock: {total_items}")
        else:
            print("El inventario está vacío.")

        input("\nPresione Enter para continuar...")


# Punto de entrada del programa
if __name__ == "__main__":
    # Limpiar la consola al iniciar
    os.system('cls' if os.name == 'nt' else 'clear')

    # Mensaje de bienvenida
    print("=" * 60)
    print("       BIENVENIDO AL SISTEMA DE GESTIÓN DE INVENTARIO")
    print("                     LIBRERÍA LIBROMAX")
    print("=" * 60)
    print("Cargando base de datos...")

    # Iniciar la aplicación
    app = LibreriaApp()
    app.ejecutar()