# ═══════════════════════════════════════════════════════════════════════════════
# REPORTS - 📊 Generación de informes y comprobantes en PDF
# ═══════════════════════════════════════════════════════════════════════════════
from fpdf import FPDF
from datetime import datetime
import os

# ─────────────────────────────────────────────────────────────────────────────────
# CLASE BASE PARA REPORTES PDF
# ─────────────────────────────────────────────────────────────────────────────────
class PDFReport(FPDF):
    def header(self):
        """📑 Mejora Gabriel: Encabezado personalizado para documentos"""
        self.set_font('Arial', 'B', 12)
        self.cell(0, 10, 'EMPRESA DE ARTÍCULOS DE LIMPIEZA - INFORME', 0, 1, 'C')
        self.ln(5)

    def footer(self):
        """📜 Mejora Gabriel: Pie de página con numeración automática"""
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Página {self.page_no()}', 0, 0, 'C')

# ─────────────────────────────────────────────────────────────────────────────────
# GENERADORES DE REPORTES
# ─────────────────────────────────────────────────────────────────────────────────
def generar_comprobante_venta(venta_id, cliente_nombre, producto_nombre, cantidad, total, forma_pago, bonificacion, fecha):
    """🧾 Mejora Gabriel: Generación de comprobantes de venta en PDF"""
    pdf = PDFReport()
    pdf.add_page()
    pdf.set_font("Arial", size=10)

    pdf.cell(0, 10, "COMPROBANTE DE VENTA", ln=True, align='C')
    pdf.ln(5)
    pdf.cell(0, 8, f"N° Venta: {venta_id}", ln=True)
    pdf.cell(0, 8, f"Cliente: {cliente_nombre}", ln=True)
    pdf.cell(0, 8, f"Producto: {producto_nombre} (x{cantidad})", ln=True)
    if bonificacion > 0:
        pdf.cell(0, 8, f"Bonificación aplicada: -${bonificacion:.2f}", ln=True)
    pdf.cell(0, 8, f"Total: ${total:.2f}", ln=True)
    pdf.cell(0, 8, f"Forma de Pago: {forma_pago}", ln=True)
    pdf.cell(0, 8, f"Fecha: {fecha}", ln=True)

    # 📄 Mejora Gabriel: Guardado automático en carpeta organizada
    os.makedirs("comprobantes", exist_ok=True)
    filename = f"comprobantes/venta_{venta_id}.pdf"
    pdf.output(filename)
    return filename

def generar_informe_mensual(ventas, mes, anio):
    """📈 Mejora Gabriel: Informe mensual de ventas con totalización automática"""
    pdf = PDFReport()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 10, f"INFORME MENSUAL DE VENTAS - {mes}/{anio}", ln=True, align='C')
    pdf.ln(10)

    pdf.set_font("Arial", 'B', 10)
    headers = ["ID", "Cliente", "Producto", "Cantidad", "Total", "Pago", "Fecha"]
    col_widths = [15, 30, 40, 20, 25, 25, 30]
    for i, header in enumerate(headers):
        pdf.cell(col_widths[i], 10, header, 1, 0, 'C')
    pdf.ln()

    pdf.set_font("Arial", size=9)
    for row in ventas:
        for i, item in enumerate(row):
            pdf.cell(col_widths[i], 10, str(item), 1, 0, 'L')
        pdf.ln()

    total_ventas = sum(row[4] for row in ventas)
    pdf.ln(5)
    pdf.set_font("Arial", 'B', 11)
    pdf.cell(0, 10, f"TOTAL VENTAS DEL MES: ${total_ventas:.2f}", ln=True, align='R')

    os.makedirs("informes", exist_ok=True)
    filename = f"informes/ventas_{anio}_{mes}.pdf"
    pdf.output(filename)
    return filename