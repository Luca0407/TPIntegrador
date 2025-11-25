# ═══════════════════════════════════════════════════════════════════════════════
# MODELOS DEL SISTEMA - Clases para gestión de datos
# ═══════════════════════════════════════════════════════════════════════════════
from database import get_connection
from datetime import datetime

# ─────────────────────────────────────────────────────────────────────────────────
# PRODUCTO - 🛒 Gestión de artículos de limpieza
# ─────────────────────────────────────────────────────────────────────────────────
class Producto:
    def __init__(self, id=None, nombre="", precio_minorista=0.0, precio_mayorista=0.0, stock=0):
        self.id = id
        self.nombre = nombre
        self.precio_minorista = precio_minorista
        self.precio_mayorista = precio_mayorista
        self.stock = stock

    @staticmethod
    def buscar_por_nombre_o_id(query):
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT * FROM productos WHERE nombre LIKE ? OR id = ?", (f"%{query}%", query))
        rows = c.fetchall()
        conn.close()
        return [Producto(*row) for row in rows]

    @staticmethod
    def actualizar_stock(producto_id, nueva_cantidad):
        conn = get_connection()
        c = conn.cursor()
        c.execute("UPDATE productos SET stock = ? WHERE id = ?", (nueva_cantidad, producto_id))
        conn.commit()
        conn.close()

    @staticmethod
    def obtener_por_id(producto_id):
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT * FROM productos WHERE id = ?", (producto_id,))
        row = c.fetchone()
        conn.close()
        return Producto(*row) if row else None

# ─────────────────────────────────────────────────────────────────────────────────
# CLIENTE - 👤 Gestión de clientes minoristas y mayoristas
# ─────────────────────────────────────────────────────────────────────────────────
class Cliente:
    def __init__(self, id=None, nombre="", dni_cuit="", tipo="minorista", tiene_cuenta_corriente=False, saldo_cuenta=0.0):
        self.id = id
        self.nombre = nombre
        self.dni_cuit = dni_cuit
        self.tipo = tipo
        self.tiene_cuenta_corriente = tiene_cuenta_corriente
        self.saldo_cuenta = saldo_cuenta

    @staticmethod
    def buscar_por_dni_o_nombre(query):
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT * FROM clientes WHERE dni_cuit LIKE ? OR nombre LIKE ?", (f"%{query}%", f"%{query}%"))
        rows = c.fetchall()
        conn.close()
        return [Cliente(*row) for row in rows]

    @staticmethod
    def obtener_por_id(cliente_id):
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT * FROM clientes WHERE id = ?", (cliente_id,))
        row = c.fetchone()
        conn.close()
        return Cliente(*row) if row else None

    def actualizar_saldo(self, nuevo_saldo):
        conn = get_connection()
        c = conn.cursor()
        c.execute("UPDATE clientes SET saldo_cuenta = ? WHERE id = ?", (nuevo_saldo, self.id))
        conn.commit()
        conn.close()
        self.saldo_cuenta = nuevo_saldo

# ─────────────────────────────────────────────────────────────────────────────────
# VENTA - 💰 Registro de transacciones de venta
# ─────────────────────────────────────────────────────────────────────────────────
class Venta:
    def __init__(self, id=None, cliente_id=0, producto_id=0, cantidad=0, precio_unitario=0.0, total=0.0,
                 forma_pago="efectivo", bonificacion_aplicada=0.0, fecha=""):
        self.id = id
        self.cliente_id = cliente_id
        self.producto_id = producto_id
        self.cantidad = cantidad
        self.precio_unitario = precio_unitario
        self.total = total
        self.forma_pago = forma_pago
        self.bonificacion_aplicada = bonificacion_aplicada
        self.fecha = fecha

    def guardar(self):
        conn = get_connection()
        c = conn.cursor()
        c.execute('''INSERT INTO ventas 
                     (cliente_id, producto_id, cantidad, precio_unitario, total, forma_pago, bonificacion_aplicada, fecha)
                     VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                  (self.cliente_id, self.producto_id, self.cantidad, self.precio_unitario, self.total,
                   self.forma_pago, self.bonificacion_aplicada, self.fecha))
        venta_id = c.lastrowid
        conn.commit()
        conn.close()
        return venta_id

# ─────────────────────────────────────────────────────────────────────────────────
# COMPRA - 📦 Registro de compras a proveedores
# ─────────────────────────────────────────────────────────────────────────────────
class Compra:
    def __init__(self, id=None, producto_id=0, cantidad=0, costo_unitario=0.0, total=0.0, fecha="", comprobante=""):
        self.id = id
        self.producto_id = producto_id
        self.cantidad = cantidad
        self.costo_unitario = costo_unitario
        self.total = total
        self.fecha = fecha
        self.comprobante = comprobante

    def guardar(self):
        conn = get_connection()
        c = conn.cursor()
        c.execute('''INSERT INTO compras 
                     (producto_id, cantidad, costo_unitario, total, fecha, comprobante)
                     VALUES (?, ?, ?, ?, ?, ?)''',
                  (self.producto_id, self.cantidad, self.costo_unitario, self.total, self.fecha, self.comprobante))
        compra_id = c.lastrowid
        conn.commit()
        conn.close()
        return compra_id

    @staticmethod
    def es_lunes(fecha_str):
        """✅ Mejora Gabriel: Validación de día lunes para compras"""
        fecha = datetime.strptime(fecha_str, '%Y-%m-%d')
        return fecha.weekday() == 0  # Lunes = 0
    
# ─────────────────────────────────────────────────────────────────────────────────
# EMPLEADO - 👨‍💼 Gestión de usuarios del sistema
# ─────────────────────────────────────────────────────────────────────────────────
class Empleado:
    def __init__(self, id=None, nombre_completo="", dni="", telefono="", email="", 
                 usuario="", clave="", rol="empleado", activo=True, fecha_creacion=""):
        self.id = id
        self.nombre_completo = nombre_completo
        self.dni = dni
        self.telefono = telefono
        self.email = email
        self.usuario = usuario
        self.clave = clave
        self.rol = rol
        self.activo = activo
        self.fecha_creacion = fecha_creacion

    def guardar(self):
        """Guarda un nuevo empleado en la base de datos
        ✨ Mejora Gabriel: Validación y almacenamiento seguro de empleados
        """
        conn = get_connection()
        c = conn.cursor()
        try:
            c.execute('''INSERT INTO empleados 
                         (nombre_completo, dni, telefono, email, usuario, clave, rol, activo, fecha_creacion)
                         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                      (self.nombre_completo, self.dni, self.telefono, self.email, 
                       self.usuario, self.clave, self.rol, self.activo, self.fecha_creacion))
            empleado_id = c.lastrowid
            conn.commit()
            conn.close()
            return empleado_id
        except Exception as e:
            conn.close()
            raise e

    @staticmethod
    def autenticar(usuario, clave):
        """Verifica las credenciales y retorna el empleado si es válido
        🔐 Mejora Gabriel: Autenticación segura de usuarios
        """
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT * FROM empleados WHERE usuario = ? AND clave = ? AND activo = 1", 
                  (usuario, clave))
        row = c.fetchone()
        conn.close()
        return Empleado(*row) if row else None

    @staticmethod
    def obtener_todos():
        """Obtiene todos los empleados"""
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT * FROM empleados ORDER BY id DESC")
        rows = c.fetchall()
        conn.close()
        return [Empleado(*row) for row in rows]

    @staticmethod
    def existe_usuario(usuario):
        """Verifica si un usuario ya existe"""
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM empleados WHERE usuario = ?", (usuario,))
        existe = c.fetchone()[0] > 0
        conn.close()
        return existe

    @staticmethod
    def existe_dni(dni):
        """Verifica si un DNI ya existe"""
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM empleados WHERE dni = ?", (dni,))
        existe = c.fetchone()[0] > 0
        conn.close()
        return existe

# ─────────────────────────────────────────────────────────────────────────────────
# CAJA - 💵 Gestión de movimientos de caja diaria
# ─────────────────────────────────────────────────────────────────────────────────
class Caja:
    @staticmethod
    def abrir_caja(fecha, monto_inicial, empleado):
        """Abre la caja del día con un monto inicial
        🔓 Mejora Gabriel: Registro de apertura con timestamp
        """
        conn = get_connection()
        c = conn.cursor()
        hora_actual = datetime.now().strftime('%H:%M:%S')
        
        try:
            c.execute('''INSERT INTO cierres_caja 
                         (fecha, monto_inicial, total_efectivo, total_transferencia, 
                          total_cuenta_corriente, total_general, estado, hora_apertura, empleado_apertura)
                         VALUES (?, ?, 0, 0, 0, 0, 'abierta', ?, ?)''',
                     (fecha, monto_inicial, hora_actual, empleado))
            
            # Registrar movimiento de apertura
            c.execute('''INSERT INTO movimientos_caja 
                         (fecha, hora, tipo, concepto, monto, empleado, observaciones)
                         VALUES (?, ?, 'ingreso', 'Apertura de caja', ?, ?, 'Monto inicial')''',
                     (fecha, hora_actual, monto_inicial, empleado))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            conn.close()
            raise e
    
    @staticmethod
    def caja_esta_abierta(fecha):
        """Verifica si la caja está abierta para la fecha dada
        ✔️ Mejora Gabriel: Validación de estado de caja
        """
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM cierres_caja WHERE fecha = ? AND estado = 'abierta'", (fecha,))
        existe = c.fetchone()[0] > 0
        conn.close()
        return existe
    
    @staticmethod
    def registrar_movimiento(fecha, tipo, concepto, monto, empleado, forma_pago=None, referencia=None, observaciones=None):
        """Registra un movimiento en la caja
        📝 Mejora Gabriel: Tracking detallado de ingresos y egresos
        """
        conn = get_connection()
        c = conn.cursor()
        hora_actual = datetime.now().strftime('%H:%M:%S')
        
        c.execute('''INSERT INTO movimientos_caja 
                     (fecha, hora, tipo, concepto, monto, forma_pago, referencia, empleado, observaciones)
                     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                 (fecha, hora_actual, tipo, concepto, monto, forma_pago, referencia, empleado, observaciones))
        conn.commit()
        conn.close()
    
    @staticmethod
    def obtener_movimientos(fecha):
        """Obtiene todos los movimientos de la caja para una fecha
        📋 Mejora Gabriel: Consulta optimizada de movimientos diarios
        """
        conn = get_connection()
        c = conn.cursor()
        c.execute('''SELECT id, hora, tipo, concepto, monto, forma_pago, referencia, empleado, observaciones
                     FROM movimientos_caja WHERE fecha = ? ORDER BY hora''', (fecha,))
        movimientos = c.fetchall()
        conn.close()
        return movimientos
    
    @staticmethod
    def obtener_estado_caja(fecha):
        """Obtiene el estado actual de la caja"""
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT * FROM cierres_caja WHERE fecha = ?", (fecha,))
        caja = c.fetchone()
        conn.close()
        return caja
    
    @staticmethod
    def calcular_totales(fecha):
        """Calcula los totales de ingresos y egresos
        🧮 Mejora Gabriel: Cálculo automático de balance de caja
        """
        conn = get_connection()
        c = conn.cursor()
        
        # Total ingresos
        c.execute("SELECT SUM(monto) FROM movimientos_caja WHERE fecha = ? AND tipo = 'ingreso'", (fecha,))
        total_ingresos = c.fetchone()[0] or 0.0
        
        # Total egresos
        c.execute("SELECT SUM(monto) FROM movimientos_caja WHERE fecha = ? AND tipo = 'egreso'", (fecha,))
        total_egresos = c.fetchone()[0] or 0.0
        
        conn.close()
        return total_ingresos, total_egresos