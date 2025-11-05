# database.py
import sqlite3

def init_db():
    conn = sqlite3.connect('limpieza.db')
    c = conn.cursor()

    # Productos
    c.execute('''CREATE TABLE IF NOT EXISTS productos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        precio_minorista REAL NOT NULL,
        precio_mayorista REAL NOT NULL,
        stock INTEGER NOT NULL DEFAULT 0
    )''')

    # Clientes
    c.execute('''CREATE TABLE IF NOT EXISTS clientes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        dni_cuit TEXT UNIQUE NOT NULL,
        tipo TEXT NOT NULL CHECK(tipo IN ('minorista', 'mayorista')),
        tiene_cuenta_corriente BOOLEAN NOT NULL DEFAULT 0,
        saldo_cuenta REAL DEFAULT 0.0
    )''')

    # Ventas
    c.execute('''CREATE TABLE IF NOT EXISTS ventas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cliente_id INTEGER NOT NULL,
        producto_id INTEGER NOT NULL,
        cantidad INTEGER NOT NULL,
        precio_unitario REAL NOT NULL,
        total REAL NOT NULL,
        forma_pago TEXT NOT NULL CHECK(forma_pago IN ('efectivo', 'cuenta_corriente', 'transferencia')),
        bonificacion_aplicada REAL DEFAULT 0.0,
        fecha DATE NOT NULL,
        FOREIGN KEY(cliente_id) REFERENCES clientes(id),
        FOREIGN KEY(producto_id) REFERENCES productos(id)
    )''')

    # Compras a Proveedor
    c.execute('''CREATE TABLE IF NOT EXISTS compras (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        producto_id INTEGER NOT NULL,
        cantidad INTEGER NOT NULL,
        costo_unitario REAL NOT NULL,
        total REAL NOT NULL,
        fecha DATE NOT NULL,
        comprobante TEXT NOT NULL,
        FOREIGN KEY(producto_id) REFERENCES productos(id)
    )''')

    # Cierre de Caja
    c.execute('''CREATE TABLE IF NOT EXISTS cierres_caja (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fecha DATE NOT NULL UNIQUE,
        total_efectivo REAL NOT NULL,
        total_transferencia REAL NOT NULL,
        total_cuenta_corriente REAL NOT NULL,
        total_general REAL NOT NULL
    )''')

    conn.commit()
    conn.close()

# ✅ ESTA FUNCIÓN DEBE ESTAR DEFINIDA AQUÍ
def get_connection():
    return sqlite3.connect('limpieza.db')