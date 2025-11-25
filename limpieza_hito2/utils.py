# ═══════════════════════════════════════════════════════════════════════════════
# UTILS - 🛠️ Funciones de utilidad y cálculos del sistema
# ═══════════════════════════════════════════════════════════════════════════════
from tkinter import messagebox
from datetime import datetime

# ─────────────────────────────────────────────────────────────────────────────────
# CONSTANTES DE BONIFICACIÓN
# ─────────────────────────────────────────────────────────────────────────────────
BONIFICACION_EFECTIVO_MINORISTA = 0.05  # 5% de descuento en efectivo

def calcular_precio_y_bonificacion(cliente, producto, cantidad, forma_pago):
    """💵 Mejora Gabriel: Cálculo inteligente de precios con bonificaciones automáticas"""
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
    """✅ Mejora Gabriel: Validación de disponibilidad de stock antes de venta"""
    if producto.stock < cantidad:
        messagebox.showerror("Stock Insuficiente", f"No hay suficiente stock de '{producto.nombre}'. Disponible: {producto.stock}")
        return False
    return True

def hoy():
    """📅 Mejora Gabriel: Obtención de fecha actual en formato estándar"""
    return datetime.now().strftime('%Y-%m-%d')

def es_lunes(fecha_str=None):
    """🗓️ Mejora Gabriel: Verificación de día lunes para restricciones de compras"""
    if fecha_str is None:
        fecha_str = hoy()
    fecha = datetime.strptime(fecha_str, '%Y-%m-%d')
    return fecha.weekday() == 0  # Lunes = 0