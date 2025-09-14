from flask import Flask, render_template, jsonify
from conexion.conexion import get_connection, create_tables

app = Flask(__name__)
create_tables()  # Crea las tablas al iniciar


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/test_db')
def test_db():
    try:
        conn = get_connection()
        conn.close()
        return "✅ Conexión a MySQL exitosa!"
    except Exception as e:
        return f"❌ Error: {str(e)}"


@app.route('/api/inventario')
def api_inventario():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    # Total productos (distintos)
    cursor.execute("SELECT COUNT(*) AS total_productos FROM productos")
    total_productos = cursor.fetchone()['total_productos']

    # Total items en stock
    cursor.execute("SELECT SUM(cantidad) AS total_items FROM productos")
    total_items = cursor.fetchone()['total_items'] or 0

    # Valor total
    cursor.execute("SELECT SUM(cantidad * precio) AS total_valor FROM productos")
    total_valor = cursor.fetchone()['total_valor'] or 0.0

    conn.close()

    return jsonify({
        'total_productos': total_productos,
        'total_items': total_items,
        'total_valor': float(total_valor)
    })


if __name__ == '__main__':
    app.run(debug=True)