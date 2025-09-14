import mysql.connector


def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="tu_contraseña",  # Usa la contraseña que configuraste
        database="desarrollo_web"
    )


def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    # Tabla de usuarios
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS usuarios (
        id_usuario INT AUTO_INCREMENT PRIMARY KEY,
        nombre VARCHAR(100) NOT NULL,
        mail VARCHAR(100) UNIQUE NOT NULL
    )
    ''')

    # Tabla de productos (ejemplo adicional)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS productos (
        id INT AUTO_INCREMENT PRIMARY KEY,
        nombre VARCHAR(100) NOT NULL,
        cantidad INT DEFAULT 0,
        precio DECIMAL(10,2) DEFAULT 0.00
    )
    ''')

    conn.commit()
    conn.close()
