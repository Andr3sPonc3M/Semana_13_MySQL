from flask import Flask, render_template, request, jsonify, flash, redirect, url_for
import sqlite3
from typing import Dict, List, Optional
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'clave-secreta-para-flask'  # Necesario para mensajes flash


# Tus clases Producto e Inventario permanecen iguales hasta la línea 92
# [Aquí va todo tu código de las clases Producto e Inventario]

# Adaptamos la clase LibreriaApp para trabajar con Flask
class LibreriaWebApp:
    def __init__(self):
        self.inventario = Inventario()

    def obtener_estadisticas(self):
        productos = self.inventario.mostrar_todos()
        total_valor = sum(p.get_cantidad() * p.get_precio() for p in productos)
        total_items = sum(p.get_cantidad() for p in productos)
        return {
            'total_productos': len(productos),
            'total_items': total_items,
            'total_valor': total_valor,
            'productos': [self.producto_a_dict(p) for p in productos]
        }

    def producto_a_dict(self, producto):
        return {
            'id': producto.get_id(),
            'nombre': producto.get_nombre(),
            'cantidad': producto.get_cantidad(),
            'precio': producto.get_precio()
        }


# Crear instancia de la aplicación
libreria_app = LibreriaWebApp()


# Rutas de la aplicación web
@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/inventario')
def api_inventario():
    estadisticas = libreria_app.obtener_estadisticas()
    return jsonify(estadisticas)


@app.route('/api/agregar', methods=['POST'])
def api_agregar():
    try:
        data = request.get_json()
        producto = Producto(
            int(data['id']),
            data['nombre'],
            int(data['cantidad']),
            float(data['precio'])
        )

        if libreria_app.inventario.añadir_producto(producto):
            return jsonify({'success': True, 'message': 'Producto añadido exitosamente'})
        else:
            return jsonify({'success': False, 'message': 'Ya existe un producto con ese ID'})

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})


@app.route('/api/eliminar/<int:id>', methods=['DELETE'])
def api_eliminar(id):
    if libreria_app.inventario.eliminar_producto(id):
        return jsonify({'success': True, 'message': 'Producto eliminado exitosamente'})
    else:
        return jsonify({'success': False, 'message': 'No existe un producto con ese ID'})


@app.route('/api/actualizar/<int:id>', methods=['PUT'])
def api_actualizar(id):
    try:
        data = request.get_json()
        cantidad = int(data['cantidad']) if 'cantidad' in data else None
        precio = float(data['precio']) if 'precio' in data else None

        if libreria_app.inventario.actualizar_producto(id, cantidad, precio):
            return jsonify({'success': True, 'message': 'Producto actualizado exitosamente'})
        else:
            return jsonify({'success': False, 'message': 'No existe un producto con ese ID'})

    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})


@app.route('/api/buscar/<string:nombre>')
def api_buscar(nombre):
    resultados = libreria_app.inventario.buscar_por_nombre(nombre)
    return jsonify({'resultados': [libreria_app.producto_a_dict(p) for p in resultados]})


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
