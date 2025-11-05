from tkinter import messagebox
from datetime import datetime

BONIFICACION_EFECTIVO_MINORISTA = 0.05  # 5%

def calcular_precio_y_bonificacion(cliente, producto, cantidad, forma_pago):
    # Determinar precio según tipo de cliente
    precio_unitario = producto.precio_mayorista if cliente.tipo == "mayorista" else producto.precio_minorista

    subtotal = precio_unitario * cantidad
    bonificacion = 0.0

    # Aplicar bonificación solo si es minorista y paga en efectivo
    if cliente.tipo == "minorista" and forma_pago == "efectivo":
        bonificacion = subtotal * BONIFICACION_EFECTIVO_MINORISTA
        subtotal -= bonificacion

    return precio_unitario, subtotal, bonificacion

def validar_stock(producto, cantidad):
    if producto.stock < cantidad:
        messagebox.showerror("Stock Insuficiente", f"No hay suficiente stock de '{producto.nombre}'. Disponible: {producto.stock}")
        return False
    return True

def hoy():
    return datetime.now().strftime('%Y-%m-%d')

def es_lunes(fecha_str=None):
    if fecha_str is None:
        fecha_str = hoy()
    fecha = datetime.strptime(fecha_str, '%Y-%m-%d')
    return fecha.weekday() == 0  # Lunes = 0