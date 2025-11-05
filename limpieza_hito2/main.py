import tkinter as tk
from tkinter import ttk, messagebox
from models import Producto, Cliente, Venta, Compra
from reports import generar_comprobante_venta, generar_informe_mensual
from utils import calcular_precio_y_bonificacion, validar_stock, hoy, es_lunes
from database import init_db, get_connection  # ← Asegúrate de importar get_connection
from datetime import datetime  # ← ¡IMPORTANTE! Para insertar_datos_prueba

class LimpiezaApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Gestión - Artículos de Limpieza")
        self.root.geometry("1024x600")
        self.vendedor_actual = "Laura Martínez"
        self.root.resizable(False, False)
        self.root.iconbitmap("limpieza.ico")

        style = ttk.Style()
        style.theme_use("alt")  # base personalizable
        style.configure("TButton", background="#44475a", foreground="white")
        style.configure("TEntry", fieldbackground="#3c3f41", foreground="white")

        init_db()
        self.insertar_datos_prueba()  # ← AHORA SÍ está definido más abajo
        self.crear_widgets()

    def dark_label(self, parent, text, **kwargs):
    # Si no pasaron bg o fg en kwargs, los asigna por defecto
        if "bg" not in kwargs:
            kwargs["bg"] = "#dcdad5"
        if "fg" not in kwargs:
            kwargs["fg"] = "white"
        return tk.Label(parent, text=text, **kwargs)

    def insertar_datos_prueba(self):
        """Inserta datos de prueba si las tablas están vacías."""
        conn = get_connection()
        c = conn.cursor()

        # Solo insertar si no hay productos
        c.execute("SELECT COUNT(*) FROM productos")
        if c.fetchone()[0] > 0:
            conn.close()
            return

        print("📌 Insertando datos de prueba...")

        # Productos
        c.execute('''INSERT INTO productos (nombre, precio_minorista, precio_mayorista, stock) VALUES
                    ('Detergente Líquido 1L', 250.0, 200.0, 50),
                    ('Lavandina 1L', 180.0, 140.0, 30),
                    ('Jabón en Polvo 800g', 300.0, 240.0, 40),
                    ('Desinfectante Multiusos 500ml', 220.0, 175.0, 25),
                    ('Limpiador de Vidrios 500ml', 190.0, 150.0, 35)''')

        # Clientes
        c.execute('''INSERT INTO clientes (nombre, dni_cuit, tipo, tiene_cuenta_corriente, saldo_cuenta) VALUES
                    ('Juan Pérez', '12345678', 'minorista', 0, 0.0),
                    ('Supermercado Norte S.A.', '30-12345678-9', 'mayorista', 1, 0.0),
                    ('Cristina Gómez', '22334455', 'minorista', 1, 0.0),
                    ('Distribuidora Sur SRL', '30-87654321-5', 'mayorista', 1, 0.0),
                    ('Martín Ruiz', '40506070', 'minorista', 0, 0.0)''')

        # Ventas de prueba (usando la fecha actual)
        hoy_str = datetime.now().strftime('%Y-%m-%d')

        # Venta 1: Juan Pérez (minorista, efectivo → bonificación)
        c.execute('''INSERT INTO ventas (cliente_id, producto_id, cantidad, precio_unitario, total, forma_pago, bonificacion_aplicada, fecha)
                    VALUES (1, 1, 2, 250.0, 475.0, 'efectivo', 25.0, ?)''', (hoy_str,))

        # Venta 2: Supermercado Norte (mayorista, cuenta corriente)
        c.execute('''INSERT INTO ventas (cliente_id, producto_id, cantidad, precio_unitario, total, forma_pago, bonificacion_aplicada, fecha)
                    VALUES (2, 3, 10, 240.0, 2400.0, 'cuenta_corriente', 0.0, ?)''', (hoy_str,))

        # Venta 3: Cristina Gómez (minorista, transferencia → sin bonificación)
        c.execute('''INSERT INTO ventas (cliente_id, producto_id, cantidad, precio_unitario, total, forma_pago, bonificacion_aplicada, fecha)
                    VALUES (3, 2, 3, 180.0, 540.0, 'transferencia', 0.0, ?)''', (hoy_str,))

        # Compra de prueba (solo si hoy es lunes)
        if datetime.now().weekday() == 0:  # Lunes
            c.execute('''INSERT INTO compras (producto_id, cantidad, costo_unitario, total, fecha, comprobante)
                        VALUES (1, 100, 120.0, 12000.0, ?, 'COMP-0001-PROV')''', (hoy_str,))
            c.execute("UPDATE productos SET stock = stock + 100 WHERE id = 1")

        # Cierre de caja de prueba (evitar duplicados con INSERT OR IGNORE)
        c.execute('''INSERT OR IGNORE INTO cierres_caja (fecha, total_efectivo, total_transferencia, total_cuenta_corriente, total_general)
                    VALUES (?, 475.0, 540.0, 2400.0, 3415.0)''', (hoy_str,))

        conn.commit()
        conn.close()
        print("✅ Datos de prueba insertados correctamente.")

    def crear_widgets(self):
        notebook = ttk.Notebook(self.root)
        tab_venta = ttk.Frame(notebook)
        tab_compra = ttk.Frame(notebook)
        tab_cierre = ttk.Frame(notebook)
        tab_informe = ttk.Frame(notebook)

        notebook.add(tab_venta, text="Registrar Venta")
        notebook.add(tab_compra, text="Registrar Compra (Lunes)")
        notebook.add(tab_cierre, text="Cierre de Caja")
        notebook.add(tab_informe, text="Informe Mensual")
        notebook.pack(expand=True, fill="both")

        # Expansión de las pestañas
        for tab in (tab_venta, tab_compra, tab_cierre, tab_informe):
            tab.rowconfigure(0, weight=1)
            tab.columnconfigure(0, weight=1)

        self.crear_tab_venta(tab_venta)
        self.crear_tab_compra(tab_compra)
        self.crear_tab_cierre(tab_cierre)
        self.crear_tab_informe(tab_informe)

    def crear_tab_venta(self, frame):
        for i in range(7):  # filas
            frame.rowconfigure(i, weight=1)
        for j in range(3):  # columnas
            frame.columnconfigure(j, weight=1)

        self.dark_label(frame, text="Buscar Cliente (DNI/CUIT o Nombre):", font=("Arial", 10, "bold")).grid(row=0, column=0, padx=10, pady=10, sticky="e")
        self.entry_cliente = tk.Entry(frame)
        self.entry_cliente.grid(row=0, column=1, padx=10, sticky="ew")
        tk.Button(frame, text="Buscar", command=self.buscar_cliente).grid(row=0, column=2, padx=10, sticky="ew")

        self.label_cliente = self.dark_label(frame, text="Cliente: -", font=("Arial", 10, "bold"), fg="blue")
        self.label_cliente.grid(row=1, column=0, columnspan=3, sticky="w", padx=10)

        self.dark_label(frame, text="Buscar Producto (Nombre o ID):", font=("Arial", 10, "bold")).grid(row=2, column=0, padx=10, pady=10, sticky="e")
        self.entry_producto = tk.Entry(frame)
        self.entry_producto.grid(row=2, column=1, padx=10, sticky="ew")
        tk.Button(frame, text="Buscar", command=self.buscar_producto).grid(row=2, column=2, padx=10, sticky="ew")

        self.listbox_productos = tk.Listbox(frame, height=5)
        self.listbox_productos.grid(row=3, column=0, columnspan=3, padx=75, pady=10, sticky="nsew")

        self.dark_label(frame, text="Cantidad:", font=("Arial", 10, "bold")).grid(row=4, column=0, padx=10, pady=10, sticky="e")
        self.entry_cantidad = tk.Entry(frame)
        self.entry_cantidad.grid(row=4, column=1, sticky="w", padx=10)

        self.dark_label(frame, text="Forma de Pago:", font=("Arial", 10, "bold")).grid(row=5, column=0, padx=10, pady=10, sticky="e")
        self.forma_pago = tk.StringVar(value="efectivo")
        opciones_pago = ["efectivo", "transferencia", "cuenta_corriente"]
        ttk.Combobox(frame, textvariable=self.forma_pago, values=opciones_pago, state="readonly").grid(row=5, column=1, sticky="ew", padx=10)

        tk.Button(frame, text="Registrar Venta", bg="green", fg="white", command=self.registrar_venta).grid(row=6, column=1, pady=20, sticky="ew")

    def crear_tab_compra(self, frame):
        frame.columnconfigure(0, weight=1)

        self.dark_label(frame, text="⚠️ Solo se permite registrar compras los LUNES", fg="red", font=("Arial", 10, "bold")).pack(pady=10)

        inputs = [
            ("ID Producto:", 10),
            ("Cantidad:", 10),
            ("Costo Unitario:", 10),
            ("N° Comprobante Proveedor:", 20),
        ]

        self.entry_compra_producto_id = tk.Entry(frame, width=10)
        self.entry_compra_cantidad = tk.Entry(frame, width=10)
        self.entry_costo_unitario = tk.Entry(frame, width=10)
        self.entry_comprobante = tk.Entry(frame, width=20)

        widgets = [
            self.entry_compra_producto_id,
            self.entry_compra_cantidad,
            self.entry_costo_unitario,
            self.entry_comprobante,
        ]

        for (label, _), widget in zip(inputs, widgets):
            self.dark_label(frame, text=label, font=("Arial", 10, "bold")).pack(pady=5)
            widget.pack(fill="x", padx=20)

        tk.Button(frame, text="Registrar Compra", command=self.registrar_compra, bg="blue", fg="white").pack(pady=20, fill="x", padx=50)

    def crear_tab_cierre(self, frame):
        frame.columnconfigure(0, weight=1)

        self.dark_label(frame, text="Cierre de Caja Diario", font=("Arial", 14, "bold")).pack(pady=20)
        tk.Button(frame, text="Generar Cierre de Hoy", command=self.generar_cierre_hoy, bg="orange", fg="white").pack(pady=10, fill="x", padx=50)
        self.label_cierre = self.dark_label(frame, text="", fg="green", font=("Arial", 10, "bold"))
        self.label_cierre.pack(pady=10)

    def crear_tab_informe(self, frame):
        frame.columnconfigure(0, weight=1)

        self.dark_label(frame, text="Generar Informe Mensual de Ventas", font=("Arial", 12, "bold")).pack(pady=20)

        frame_fechas = tk.Frame(frame, bg="#dcdad5")
        frame_fechas.pack(pady=10, fill="x")

        for i in range(4):
            frame_fechas.columnconfigure(i, weight=1)

        self.dark_label(frame_fechas, text="Mes (1-12):", font=("Arial", 10, "bold")).grid(row=0, column=0, padx=5, sticky="e")
        self.entry_mes = tk.Entry(frame_fechas)
        self.entry_mes.grid(row=0, column=1, padx=5, sticky="ew")

        self.dark_label(frame_fechas, text="Año (ej: 2025):", font=("Arial", 10, "bold")).grid(row=0, column=2, padx=5, sticky="e")
        self.entry_anio = tk.Entry(frame_fechas)
        self.entry_anio.grid(row=0, column=3, padx=5, sticky="ew")

        tk.Button(frame, text="Generar Informe PDF", command=self.generar_informe_mensual, bg="purple", fg="white").pack(pady=20, fill="x", padx=50)


    # === FUNCIONES DE NEGOCIO ===

    def buscar_cliente(self):
        query = self.entry_cliente.get().strip()
        if not query:
            messagebox.showwarning("Advertencia", "Ingrese DNI/CUIT o nombre.")
            return

        clientes = Cliente.buscar_por_dni_o_nombre(query)
        if len(clientes) == 1:
            self.cliente_actual = clientes[0]
            tipo = "Minorista" if self.cliente_actual.tipo == "minorista" else "Mayorista"
            cuenta = "Sí" if self.cliente_actual.tiene_cuenta_corriente else "No"
            self.label_cliente.config(text=f"Cliente: {self.cliente_actual.nombre} - {tipo} - Cta.Cte: {cuenta}")
        elif len(clientes) > 1:
            messagebox.showinfo("Múltiples coincidencias", "Por favor refine la búsqueda.")
        else:
            messagebox.showinfo("No encontrado", "Cliente no registrado.")

    def buscar_producto(self):
        query = self.entry_producto.get().strip()
        if not query:
            messagebox.showwarning("Advertencia", "Ingrese nombre o ID de producto.")
            return

        productos = Producto.buscar_por_nombre_o_id(query)
        self.listbox_productos.delete(0, tk.END)
        self.productos_encontrados = productos

        for prod in productos:
            self.listbox_productos.insert(tk.END, f"{prod.nombre} - Stock: {prod.stock} - P.Min: ${prod.precio_minorista} - P.May: ${prod.precio_mayorista} - ID: {prod.id}")

    def registrar_venta(self):
        if not hasattr(self, 'cliente_actual'):
            messagebox.showerror("Error", "Primero busque y seleccione un cliente.")
            return

        seleccion = self.listbox_productos.curselection()
        if not seleccion:
            messagebox.showerror("Error", "Seleccione un producto.")
            return

        producto = self.productos_encontrados[seleccion[0]]
        try:
            cantidad = int(self.entry_cantidad.get())
        except ValueError:
            messagebox.showerror("Error", "Cantidad debe ser un número entero.")
            return

        if not validar_stock(producto, cantidad):
            return

        forma_pago = self.forma_pago.get()

        # Validar cuenta corriente
        if forma_pago == "cuenta_corriente" and not self.cliente_actual.tiene_cuenta_corriente:
            messagebox.showerror("Error", "Este cliente no tiene habilitada la cuenta corriente.")
            return

        # Calcular precio y bonificación
        precio_unitario, total, bonificacion = calcular_precio_y_bonificacion(
            self.cliente_actual, producto, cantidad, forma_pago
        )

        # Registrar venta
        venta = Venta(
            cliente_id=self.cliente_actual.id,
            producto_id=producto.id,
            cantidad=cantidad,
            precio_unitario=precio_unitario,
            total=total,
            forma_pago=forma_pago,
            bonificacion_aplicada=bonificacion,
            fecha=hoy()
        )
        venta_id = venta.guardar()

        # Actualizar stock
        nuevo_stock = producto.stock - cantidad
        Producto.actualizar_stock(producto.id, nuevo_stock)

        # Actualizar saldo de cuenta corriente si aplica
        if forma_pago == "cuenta_corriente":
            nuevo_saldo = self.cliente_actual.saldo_cuenta + total
            self.cliente_actual.actualizar_saldo(nuevo_saldo)

        # Generar comprobante
        filename = generar_comprobante_venta(
            venta_id, self.cliente_actual.nombre, producto.nombre, cantidad, total, forma_pago, bonificacion, hoy()
        )

        messagebox.showinfo("Éxito", f"Venta registrada.\nComprobante: {filename}")

        # Resetear campos
        self.entry_cliente.delete(0, tk.END)
        self.entry_producto.delete(0, tk.END)
        self.entry_cantidad.delete(0, tk.END)
        self.listbox_productos.delete(0, tk.END)
        self.label_cliente.config(text="Cliente: -")

    def registrar_compra(self):
        if not es_lunes():
            messagebox.showerror("Error", "Solo se pueden registrar compras los LUNES.")
            return

        try:
            producto_id = int(self.entry_compra_producto_id.get())
            cantidad = int(self.entry_compra_cantidad.get())
            costo_unitario = float(self.entry_costo_unitario.get())
            comprobante = self.entry_comprobante.get().strip()
        except ValueError:
            messagebox.showerror("Error", "Verifique que todos los campos numéricos sean válidos.")
            return

        if not comprobante:
            messagebox.showerror("Error", "Debe ingresar número de comprobante.")
            return

        producto = Producto.obtener_por_id(producto_id)
        if not producto:
            messagebox.showerror("Error", "Producto no encontrado.")
            return

        total = cantidad * costo_unitario

        compra = Compra(
            producto_id=producto_id,
            cantidad=cantidad,
            costo_unitario=costo_unitario,
            total=total,
            fecha=hoy(),
            comprobante=comprobante
        )
        compra.guardar()

        # Actualizar stock
        nuevo_stock = producto.stock + cantidad
        Producto.actualizar_stock(producto_id, nuevo_stock)

        messagebox.showinfo("Éxito", f"Compra registrada. Stock actualizado: {nuevo_stock}")
        self.entry_compra_producto_id.delete(0, tk.END)
        self.entry_compra_cantidad.delete(0, tk.END)
        self.entry_costo_unitario.delete(0, tk.END)
        self.entry_comprobante.delete(0, tk.END)

    def generar_cierre_hoy(self):
        conn = get_connection()
        c = conn.cursor()
        fecha = hoy()

        c.execute('''SELECT forma_pago, SUM(total) FROM ventas WHERE fecha = ? GROUP BY forma_pago''', (fecha,))
        resultados = c.fetchall()

        totales = {"efectivo": 0.0, "transferencia": 0.0, "cuenta_corriente": 0.0}
        for forma, total in resultados:
            totales[forma] = total

        total_general = sum(totales.values())

        # Verificar si ya existe cierre
        c.execute("SELECT id FROM cierres_caja WHERE fecha = ?", (fecha,))
        if c.fetchone():
            messagebox.showwarning("Advertencia", "Ya existe un cierre de caja para hoy.")
            conn.close()
            return

        # Registrar cierre
        c.execute('''INSERT INTO cierres_caja (fecha, total_efectivo, total_transferencia, total_cuenta_corriente, total_general)
                    VALUES (?, ?, ?, ?, ?)''',
                (fecha, totales["efectivo"], totales["transferencia"], totales["cuenta_corriente"], total_general))
        conn.commit()
        conn.close()

        mensaje = f"Cierre de caja registrado para {fecha}:\n"
        mensaje += f"Efectivo: ${totales['efectivo']:.2f}\n"
        mensaje += f"Transferencia: ${totales['transferencia']:.2f}\n"
        mensaje += f"Cuenta Corriente: ${totales['cuenta_corriente']:.2f}\n"
        mensaje += f"TOTAL: ${total_general:.2f}"

        self.label_cierre.config(text=mensaje)
        messagebox.showinfo("Cierre Generado", mensaje)

    def generar_informe_mensual(self):
        try:
            mes = int(self.entry_mes.get())
            anio = int(self.entry_anio.get())
        except ValueError:
            messagebox.showerror("Error", "Mes y Año deben ser números válidos.")
            return

        if not (1 <= mes <= 12):
            messagebox.showerror("Error", "Mes debe estar entre 1 y 12.")
            return

        fecha_inicio = f"{anio}-{mes:02d}-01"
        if mes == 12:
            fecha_fin = f"{anio + 1}-01-01"
        else:
            fecha_fin = f"{anio}-{mes + 1:02d}-01"

        conn = get_connection()
        c = conn.cursor()
        c.execute('''SELECT v.id, c.nombre, p.nombre, v.cantidad, v.total, v.forma_pago, v.fecha
                    FROM ventas v
                    JOIN clientes c ON v.cliente_id = c.id
                    JOIN productos p ON v.producto_id = p.id
                    WHERE v.fecha >= ? AND v.fecha < ?''', (fecha_inicio, fecha_fin))
        ventas = c.fetchall()
        conn.close()

        if not ventas:
            messagebox.showinfo("Informar", "No hay ventas en el período seleccionado.")
            return

        filepath = generar_informe_mensual(ventas, mes, anio)
        messagebox.showinfo("Informe Generado", f"Guardado en:\n{filepath}")

if __name__ == "__main__":
    root = tk.Tk()
    app = LimpiezaApp(root)
    root.mainloop()