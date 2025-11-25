# ═══════════════════════════════════════════════════════════════════════════════
# DATABASE - 💾 Configuración y gestión de la base de datos SQLite
# ═══════════════════════════════════════════════════════════════════════════════
import sqlite3

def init_db():
    """🔧 Mejora Gabriel: Inicialización completa de todas las tablas del sistema"""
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

    # Apertura y Cierre de Caja
    c.execute('''CREATE TABLE IF NOT EXISTS cierres_caja (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fecha DATE NOT NULL UNIQUE,
        monto_inicial REAL NOT NULL DEFAULT 0.0,
        total_efectivo REAL NOT NULL,
        total_transferencia REAL NOT NULL,
        total_cuenta_corriente REAL NOT NULL,
        total_general REAL NOT NULL,
        estado TEXT NOT NULL DEFAULT 'abierta' CHECK(estado IN ('abierta', 'cerrada')),
        hora_apertura TEXT,
        hora_cierre TEXT,
        empleado_apertura TEXT,
        empleado_cierre TEXT
    )''')
    
    # Movimientos de Caja
    c.execute('''CREATE TABLE IF NOT EXISTS movimientos_caja (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fecha DATE NOT NULL,
        hora TEXT NOT NULL,
        tipo TEXT NOT NULL CHECK(tipo IN ('ingreso', 'egreso')),
        concepto TEXT NOT NULL,
        monto REAL NOT NULL,
        forma_pago TEXT,
        referencia TEXT,
        empleado TEXT NOT NULL,
        observaciones TEXT
    )''')

    # Empleados
    c.execute('''CREATE TABLE IF NOT EXISTS empleados (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre_completo TEXT NOT NULL,
        dni TEXT UNIQUE NOT NULL,
        telefono TEXT,
        email TEXT,
        usuario TEXT UNIQUE NOT NULL,
        clave TEXT NOT NULL,
        rol TEXT NOT NULL CHECK(rol IN ('admin', 'empleado')),
        activo BOOLEAN NOT NULL DEFAULT 1,
        fecha_creacion DATE NOT NULL
    )''')

    # Insertar usuario admin por defecto si no existe
    c.execute("SELECT COUNT(*) FROM empleados WHERE usuario = 'admin'")
    if c.fetchone()[0] == 0:
        from datetime import datetime
        fecha_actual = datetime.now().strftime('%Y-%m-%d')
        c.execute('''INSERT INTO empleados 
                     (nombre_completo, dni, telefono, email, usuario, clave, rol, activo, fecha_creacion)
                     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                  ('Administrador del Sistema', '00000000', '-', 'admin@sistema.com', 
                   'admin', 'admin', 'admin', 1, fecha_actual))


    conn.commit()
    conn.close()

    # Migrar tabla cierres_caja si es necesario
    migrar_tabla_cierres_caja()

def migrar_tabla_cierres_caja():
    """Migra la tabla cierres_caja agregando las nuevas columnas si no existen
    🔄 Mejora Gabriel: Sistema de migración automática para actualizaciones de esquema
    """
    conn = sqlite3.connect('limpieza.db')
    c = conn.cursor()
    
    # Verificar si la columna 'estado' existe
    c.execute("PRAGMA table_info(cierres_caja)")
    columnas = [columna[1] for columna in c.fetchall()]
    
    if 'estado' not in columnas:
        print("🔄 Migrando tabla cierres_caja...")
        
        try:
            # Agregar nuevas columnas
            c.execute("ALTER TABLE cierres_caja ADD COLUMN monto_inicial REAL NOT NULL DEFAULT 0.0")
            c.execute("ALTER TABLE cierres_caja ADD COLUMN estado TEXT NOT NULL DEFAULT 'cerrada'")
            c.execute("ALTER TABLE cierres_caja ADD COLUMN hora_apertura TEXT")
            c.execute("ALTER TABLE cierres_caja ADD COLUMN hora_cierre TEXT")
            c.execute("ALTER TABLE cierres_caja ADD COLUMN empleado_apertura TEXT")
            c.execute("ALTER TABLE cierres_caja ADD COLUMN empleado_cierre TEXT")
            
            conn.commit()
            print("✅ Migración completada exitosamente.")
        except Exception as e:
            print(f"⚠️ Error en migración: {e}")
    
    conn.close()

def get_connection():
    """🔗 Mejora Gabriel: Conexión centralizada a la base de datos"""
    return sqlite3.connect('limpieza.db')