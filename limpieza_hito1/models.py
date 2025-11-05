from database import get_connection
from datetime import datetime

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
        fecha = datetime.strptime(fecha_str, '%Y-%m-%d')
        return fecha.weekday() == 0  # Lunes = 0