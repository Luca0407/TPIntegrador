import tkinter as tk
from tkinter import ttk, messagebox
from models import Producto, Cliente, Venta, Compra, Empleado, Caja
from reports import generar_comprobante_venta, generar_informe_mensual
from utils import calcular_precio_y_bonificacion, validar_stock, hoy
from database import init_db, get_connection  # ← Asegúrate de importar get_connection
from datetime import datetime  # ← ¡IMPORTANTE! Para insertar_datos_prueba


#ventana de login
class LoginWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Gestión")
        self.root.geometry("900x600")
        self.root.resizable(False, False)
        self.root.configure(bg="#1a1a2e")
        
        # Centrar la ventana
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
        
        try:
            self.root.iconbitmap("limpieza.ico")
        except:
            pass
        
        self.autenticado = False
        self.empleado_logueado = None
        self.crear_interfaz()
        
    def crear_interfaz(self):
        # Frame contenedor principal
        main_container = tk.Frame(self.root, bg="#1a1a2e")
        main_container.pack(expand=True, fill="both")
        
        # LADO IZQUIERDO - Panel de bienvenida
        left_panel = tk.Frame(main_container, bg="#16213e", width=450)
        left_panel.pack(side="left", fill="both", expand=True)
        left_panel.pack_propagate(False)
        
        # Contenido del panel izquierdo
        left_content = tk.Frame(left_panel, bg="#16213e")
        left_content.place(relx=0.5, rely=0.5, anchor="center")
        
        # Icono grande (simulado con texto)
        icon_label = tk.Label(left_content, text="🧼", font=("Segoe UI", 80),
                             bg="#16213e", fg="#3498db")
        icon_label.pack(pady=(0, 20))
        
        # Título grande
        welcome_title = tk.Label(left_content, text="Sistema de Gestión", 
                                font=("Segoe UI", 28, "bold"), bg="#16213e", fg="white")
        welcome_title.pack(pady=(0, 10))
        
        # Subtítulo
        welcome_subtitle = tk.Label(left_content, text="Artículos de Limpieza", 
                                    font=("Segoe UI", 14), bg="#16213e", fg="#bdc3c7")
        welcome_subtitle.pack(pady=(0, 30))
        
        # Características del sistema 
        features = [
            "✓ Gestión de ventas y compras",
            "✓ Control de inventario",
            "✓ Administración de clientes",
            "✓ Gestión de caja diaria",
            "✓ Informes y reportes"
        ]
        
        for feature in features:
            feature_label = tk.Label(left_content, text=feature, 
                                    font=("Segoe UI", 11), bg="#16213e", 
                                    fg="#95a5a6", anchor="w")
            feature_label.pack(anchor="w", pady=3)
        
        # LADO DERECHO - Formulario de login
        right_panel = tk.Frame(main_container, bg="white", width=450)
        right_panel.pack(side="right", fill="both")
        right_panel.pack_propagate(False)
        
        # Contenedor del formulario
        form_container = tk.Frame(right_panel, bg="white")
        form_container.place(relx=0.5, rely=0.5, anchor="center")
        
        # Título del formulario
        form_title = tk.Label(form_container, text="Iniciar Sesión", 
                             font=("Segoe UI", 24, "bold"), bg="white", fg="#2c3e50")
        form_title.pack(pady=(0, 10))
        
        form_subtitle = tk.Label(form_container, text="Ingresa tus credenciales para continuar", 
                                font=("Segoe UI", 10), bg="white", fg="#7f8c8d")
        form_subtitle.pack(pady=(0, 40))
        
        # Campo de usuario
        tk.Label(form_container, text="USUARIO", font=("Segoe UI", 9, "bold"), 
                bg="white", fg="#7f8c8d").pack(anchor="w", padx=5)
        
        user_container = tk.Frame(form_container, bg="white", highlightbackground="#e0e0e0", 
                                  highlightthickness=2, highlightcolor="#3498db")
        user_container.pack(fill="x", pady=(5, 20))
        
        # Icono de usuario
        user_icon = tk.Label(user_container, text="👤", font=("Segoe UI", 14), 
                            bg="white", fg="#7f8c8d")
        user_icon.pack(side="left", padx=(10, 5))
        
        self.entry_usuario = tk.Entry(user_container, font=("Segoe UI", 12), 
                                      bg="white", fg="#2c3e50", relief="flat", 
                                      insertbackground="#3498db", bd=0)
        self.entry_usuario.pack(side="left", fill="x", expand=True, pady=12, padx=(5, 10))
        self.entry_usuario.focus()
        
        # Campo de contraseña
        tk.Label(form_container, text="CONTRASEÑA", font=("Segoe UI", 9, "bold"), 
                bg="white", fg="#7f8c8d").pack(anchor="w", padx=5)
        
        pass_container = tk.Frame(form_container, bg="white", highlightbackground="#e0e0e0", 
                                 highlightthickness=2, highlightcolor="#3498db")
        pass_container.pack(fill="x", pady=(5, 30))
        
        # Icono de contraseña
        pass_icon = tk.Label(pass_container, text="🔒", font=("Segoe UI", 14), 
                            bg="white", fg="#7f8c8d")
        pass_icon.pack(side="left", padx=(10, 5))
        
        self.entry_password = tk.Entry(pass_container, font=("Segoe UI", 12), 
                                       bg="white", fg="#2c3e50", relief="flat", 
                                       show="●", insertbackground="#3498db", bd=0)
        self.entry_password.pack(side="left", fill="x", expand=True, pady=12, padx=(5, 10))
        
        # Botón de login con gradiente simulado
        btn_login = tk.Button(form_container, text="INGRESAR AL SISTEMA", 
                             font=("Segoe UI", 12, "bold"),
                             bg="#3498db", fg="white", command=self.verificar_login,
                             cursor="hand2", relief="flat", bd=0, 
                             activebackground="#2980b9", activeforeground="white")
        btn_login.pack(fill="x", pady=(0, 20), ipady=15)
        
        # Texto de ayuda
        help_text = tk.Label(form_container, text="Usuario por defecto: admin / admin", 
                            font=("Segoe UI", 9), bg="white", fg="#95a5a6")
        help_text.pack(pady=(10, 0))
        
        # Versión del sistema
        version_label = tk.Label(right_panel, text="v1.0.0", 
                                font=("Segoe UI", 8), bg="white", fg="#bdc3c7")
        version_label.place(relx=0.5, rely=0.95, anchor="center")
        
        # Bind Enter key para login rápido
        self.entry_usuario.bind('<Return>', lambda e: self.entry_password.focus())
        self.entry_password.bind('<Return>', lambda e: self.verificar_login())
        
        # Efectos hover en botón
        def on_enter(e):
            btn_login['bg'] = '#2980b9'
        def on_leave(e):
            btn_login['bg'] = '#3498db'
        
        btn_login.bind("<Enter>", on_enter)
        btn_login.bind("<Leave>", on_leave)
        
        # Efectos focus en campos
        def on_focus_user(e):
            user_container.config(highlightbackground="#3498db", highlightthickness=2)
        def on_focus_out_user(e):
            user_container.config(highlightbackground="#e0e0e0", highlightthickness=2)
        
        def on_focus_pass(e):
            pass_container.config(highlightbackground="#3498db", highlightthickness=2)
        def on_focus_out_pass(e):
            pass_container.config(highlightbackground="#e0e0e0", highlightthickness=2)
        
        self.entry_usuario.bind("<FocusIn>", on_focus_user)
        self.entry_usuario.bind("<FocusOut>", on_focus_out_user)
        self.entry_password.bind("<FocusIn>", on_focus_pass)
        self.entry_password.bind("<FocusOut>", on_focus_out_pass)
        
    def verificar_login(self):
        usuario = self.entry_usuario.get().strip()
        password = self.entry_password.get().strip()
        
        if not usuario or not password:
            messagebox.showwarning("Advertencia", "Debe ingresar usuario y contraseña.")
            return
        
        # Autenticar contra la base de datos
        empleado = Empleado.autenticar(usuario, password)
        
        if empleado:
            self.autenticado = True
            self.empleado_logueado = empleado
            messagebox.showinfo("Bienvenido", f"Hola {empleado.nombre_completo}!\nRol: {empleado.rol.upper()}")
            self.root.destroy()
        else:
            messagebox.showerror("Error de Autenticación", 
                               "Usuario o contraseña incorrectos.")
            self.entry_password.delete(0, tk.END)
            self.entry_usuario.focus()

# ═══════════════════════════════════════════════════════════════════════════════
# VENTANA PRINCIPAL - Aplicación de Gestión de Artículos de Limpieza
# ═══════════════════════════════════════════════════════════════════════════════
class LimpiezaApp:
    # Type annotations for dynamically created attributes
    entry_emp_nombre: tk.Entry
    entry_emp_dni: tk.Entry
    entry_emp_telefono: tk.Entry
    entry_emp_email: tk.Entry
    entry_emp_usuario: tk.Entry
    entry_emp_clave: tk.Entry
    combo_emp_rol: ttk.Combobox
    
    def __init__(self, root, empleado_logueado):
        self.root = root
        self.empleado_logueado = empleado_logueado
        self.cliente_actual = None
        self.root.title(f"Sistema de Gestión - {empleado_logueado.nombre_completo}")
        
        # Configurar pantalla completa
        self.root.state('zoomed')  # Maximizar en Windows
        
        self.vendedor_actual = empleado_logueado.nombre_completo
        self.root.resizable(True, True)
        self.root.configure(bg="#f5f7fa")
        self.root.minsize(1024, 600)
        
        try:
            self.root.iconbitmap("limpieza.ico")
        except:
            pass

        # Estilos modernos
        self.configurar_estilos()

        init_db()
        self.insertar_datos_prueba()
        self.crear_widgets()
    
    def configurar_estilos(self):
        """Configura estilos modernos para la aplicación
        ✨ Mejora Gabriel: Estilos personalizados para componentes Tkinter
        """
        style = ttk.Style()
        style.theme_use("clam")
        
        # Notebook (pestañas)
        style.configure("TNotebook", background="#f5f7fa", borderwidth=0)
        style.configure("TNotebook.Tab", 
                       background="#ecf0f1", 
                       foreground="#2c3e50",
                       padding=[20, 10],
                       font=("Segoe UI", 10, "bold"))
        style.map("TNotebook.Tab",
                 background=[("selected", "#3498db")],
                 foreground=[("selected", "white")],
                 expand=[("selected", [1, 1, 1, 0])])
        
        # Treeview (tablas)
        style.configure("Treeview",
                       background="white",
                       foreground="#2c3e50",
                       rowheight=28,
                       fieldbackground="white",
                       font=("Segoe UI", 9),
                       borderwidth=0)
        style.configure("Treeview.Heading",
                       background="#34495e",
                       foreground="white",
                       relief="flat",
                       font=("Segoe UI", 10, "bold"))
        style.map("Treeview.Heading",
                 background=[("active", "#2c3e50")])
        style.map("Treeview",
                 background=[("selected", "#3498db")],
                 foreground=[("selected", "white")])
        
        # Combobox
        style.configure("TCombobox",
                       fieldbackground="white",
                       background="#3498db",
                       foreground="#2c3e50",
                       arrowcolor="#3498db",
                       borderwidth=1,
                       relief="flat")
        
        # Frame
        style.configure("TFrame", background="#f5f7fa")

    def modern_label(self, parent, text, **kwargs):
        """Crea un label con estilo moderno"""
        if "bg" not in kwargs:
            kwargs["bg"] = "#f5f7fa"
        if "fg" not in kwargs:
            kwargs["fg"] = "#2c3e50"
        if "font" not in kwargs:
            kwargs["font"] = ("Segoe UI", 10)
        return tk.Label(parent, text=text, **kwargs)
    
    def modern_button(self, parent, text, command, color="#3498db", **kwargs):
        """Crea un botón con estilo moderno"""
        btn = tk.Button(parent, text=text, command=command,
                       bg=color, fg="white", font=("Segoe UI", 10, "bold"),
                       cursor="hand2", relief="flat", bd=0,
                       activebackground=self.darken_color(color),
                       activeforeground="white", **kwargs)
        
        # Efectos hover
        def on_enter(e):
            btn['bg'] = self.darken_color(color)
        def on_leave(e):
            btn['bg'] = color
        
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        return btn
    
    def darken_color(self, color):
        """Oscurece un color hex"""
        colors = {
            "#3498db": "#2980b9",
            "#e74c3c": "#c0392b",
            "#2ecc71": "#27ae60",
            "#f39c12": "#d68910",
            "#9b59b6": "#8e44ad",
            "#1abc9c": "#16a085"
        }
        return colors.get(color, "#2c3e50")

    def insertar_datos_prueba(self):
        """Inserta datos de prueba si las tablas están vacías.
        📝 Mejora Gabriel: Datos de ejemplo para facilitar pruebas del sistema
        """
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
        # Frame superior con información del usuario y botón de cierre de sesión
        header_frame = tk.Frame(self.root, bg="#34495e", height=60)
        header_frame.pack(fill="x", side="top")
        header_frame.pack_propagate(False)
        
        # Frame izquierdo con info del usuario
        left_frame = tk.Frame(header_frame, bg="#34495e")
        left_frame.pack(side="left", padx=25, pady=15)
        
        # Nombre del usuario
        label_nombre = tk.Label(left_frame, 
                               text=self.empleado_logueado.nombre_completo, 
                               font=("Segoe UI", 13, "bold"), 
                               bg="#34495e", fg="white")
        label_nombre.pack(anchor="w")
        
        # Botón de cierre de sesión moderno
        btn_logout = tk.Button(header_frame, text="⏻ Cerrar Sesión", 
                              command=self.cerrar_sesion, bg="#e74c3c", fg="white",
                              font=("Segoe UI", 10, "bold"), cursor="hand2", 
                              relief="flat", bd=0, padx=20, pady=8,
                              activebackground="#c0392b", activeforeground="white")
        btn_logout.pack(side="right", padx=25, pady=15)
        
        # Efecto hover
        def on_enter(e):
            btn_logout['bg'] = '#c0392b'
        def on_leave(e):
            btn_logout['bg'] = '#e74c3c'
        btn_logout.bind("<Enter>", on_enter)
        btn_logout.bind("<Leave>", on_leave)
        
        notebook = ttk.Notebook(self.root)
        
        # Pestañas comunes para todos (empleados y admin)
        tab_venta = ttk.Frame(notebook)
        tab_compra = ttk.Frame(notebook)
        tab_clientes = ttk.Frame(notebook)
        tab_productos = ttk.Frame(notebook)
        tab_cierre = ttk.Frame(notebook)
        
        notebook.add(tab_venta, text="Ventas")
        notebook.add(tab_compra, text="Compras")
        notebook.add(tab_clientes, text="Clientes")
        notebook.add(tab_productos, text="Productos")
        notebook.add(tab_cierre, text="Caja")
        
        tab_venta.rowconfigure(0, weight=1)
        tab_venta.columnconfigure(0, weight=1)
        tab_compra.rowconfigure(0, weight=1)
        tab_compra.columnconfigure(0, weight=1)
        tab_clientes.rowconfigure(0, weight=1)
        tab_clientes.columnconfigure(0, weight=1)
        tab_productos.rowconfigure(0, weight=1)
        tab_productos.columnconfigure(0, weight=1)
        tab_cierre.rowconfigure(0, weight=1)
        tab_cierre.columnconfigure(0, weight=1)
        
        self.crear_tab_venta(tab_venta)
        self.crear_tab_compra(tab_compra)
        self.crear_tab_clientes(tab_clientes)
        self.crear_tab_productos(tab_productos)
        self.crear_tab_cierre(tab_cierre)
        
        # Pestañas solo para administradores
        if self.empleado_logueado.rol == "admin":
            tab_informe = ttk.Frame(notebook)
            tab_empleados = ttk.Frame(notebook)
            
            notebook.add(tab_informe, text="Informe Mensual")
            notebook.add(tab_empleados, text="Gestión de Empleados")
            
            tab_informe.rowconfigure(0, weight=1)
            tab_informe.columnconfigure(0, weight=1)
            tab_empleados.rowconfigure(0, weight=1)
            tab_empleados.columnconfigure(0, weight=1)
            
            self.crear_tab_informe(tab_informe)
            self.crear_tab_empleados(tab_empleados)
        
        notebook.pack(expand=True, fill="both")

    def crear_tab_venta(self, frame):
        """📊 Mejora Gabriel: Interfaz optimizada para registro de ventas con secciones organizadas"""
        # Crear frame interno para poder usar bg
        inner_frame = tk.Frame(frame, bg="#f5f7fa")
        inner_frame.pack(expand=True, fill="both", padx=20, pady=20)
        
        # Título principal
        titulo = tk.Label(inner_frame, text="Registro de Ventas", 
                         font=("Segoe UI", 18, "bold"), bg="#f5f7fa", fg="#2c3e50")
        titulo.pack(pady=(0, 20))
        
        # ===== SECCIÓN 1: BÚSQUEDA DE CLIENTE =====
        cliente_frame = tk.LabelFrame(inner_frame, text=" 1. Seleccionar Cliente ", 
                                      font=("Segoe UI", 12, "bold"), bg="white", 
                                      fg="#2c3e50", padx=25, pady=20, relief="flat", bd=2)
        cliente_frame.pack(fill="x", pady=(0, 15))
        
        tk.Label(cliente_frame, text="Buscar por DNI/CUIT o Nombre:", 
                font=("Segoe UI", 10, "bold"), bg="white", fg="#5a6c7d").pack(anchor="w", pady=(0, 8))
        
        buscar_cliente_frame = tk.Frame(cliente_frame, bg="white")
        buscar_cliente_frame.pack(fill="x", pady=(0, 10))
        
        self.entry_cliente = tk.Entry(buscar_cliente_frame, font=("Segoe UI", 11), 
                                      bg="#ecf0f1", relief="flat", bd=2)
        self.entry_cliente.pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 10))
        
        self.modern_button(buscar_cliente_frame, text="🔍 Buscar Cliente", 
                          command=self.buscar_cliente, color="#3498db", padx=20, pady=8).pack(side="left")
        
        # Label para mostrar cliente seleccionado
        self.label_cliente = tk.Label(cliente_frame, text="", 
                                      font=("Segoe UI", 11, "bold"), bg="white", fg="#27ae60")
        self.label_cliente.pack(pady=(5, 0), anchor="w")
        
        # ===== SECCIÓN 2: BÚSQUEDA DE PRODUCTO =====
        producto_frame = tk.LabelFrame(inner_frame, text=" 2. Seleccionar Producto ", 
                                       font=("Segoe UI", 12, "bold"), bg="white", 
                                       fg="#2c3e50", padx=25, pady=20, relief="flat", bd=2)
        producto_frame.pack(fill="both", expand=True, pady=(0, 15))
        
        tk.Label(producto_frame, text="Buscar por Nombre o ID:", 
                font=("Segoe UI", 10, "bold"), bg="white", fg="#5a6c7d").pack(anchor="w", pady=(0, 8))
        
        buscar_producto_frame = tk.Frame(producto_frame, bg="white")
        buscar_producto_frame.pack(fill="x", pady=(0, 10))
        
        self.entry_producto = tk.Entry(buscar_producto_frame, font=("Segoe UI", 11), 
                                       bg="#ecf0f1", relief="flat", bd=2)
        self.entry_producto.pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 10))
        
        self.modern_button(buscar_producto_frame, text="🔍 Buscar Producto", 
                          command=self.buscar_producto, color="#3498db", padx=20, pady=8).pack(side="left")
        
        # Listbox para productos con scrollbar
        tk.Label(producto_frame, text="Productos encontrados:", 
                font=("Segoe UI", 10, "bold"), bg="white", fg="#5a6c7d").pack(anchor="w", pady=(10, 5))
        
        listbox_frame = tk.Frame(producto_frame, bg="white")
        listbox_frame.pack(fill="both", expand=True)
        
        scrollbar = tk.Scrollbar(listbox_frame, orient="vertical")
        self.listbox_productos = tk.Listbox(listbox_frame, height=6, font=("Segoe UI", 10),
                                            bg="#ecf0f1", relief="flat", bd=2,
                                            yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.listbox_productos.yview)
        
        self.listbox_productos.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # ===== SECCIÓN 3: DETALLES DE VENTA =====
        detalles_frame = tk.LabelFrame(inner_frame, text=" 3. Detalles de la Venta ", 
                                       font=("Segoe UI", 12, "bold"), bg="white", 
                                       fg="#2c3e50", padx=25, pady=20, relief="flat", bd=2)
        detalles_frame.pack(fill="x", pady=(0, 15))
        
        # Grid para campos
        campos_frame = tk.Frame(detalles_frame, bg="white")
        campos_frame.pack(fill="x")
        campos_frame.columnconfigure(1, weight=1)
        
        # Cantidad
        tk.Label(campos_frame, text="Cantidad:", font=("Segoe UI", 10, "bold"), 
                bg="white", fg="#5a6c7d").grid(row=0, column=0, sticky="w", pady=(0, 15))
        self.entry_cantidad = tk.Entry(campos_frame, font=("Segoe UI", 11), 
                                       bg="#ecf0f1", relief="flat", bd=2, width=15)
        self.entry_cantidad.grid(row=0, column=1, sticky="w", pady=(0, 15), ipady=8, padx=(10, 0))
        
        # Forma de pago
        tk.Label(campos_frame, text="Forma de Pago:", font=("Segoe UI", 10, "bold"), 
                bg="white", fg="#5a6c7d").grid(row=1, column=0, sticky="w")
        self.forma_pago = tk.StringVar(value="efectivo")
        opciones_pago = ["efectivo", "transferencia", "cuenta_corriente"]
        combo_pago = ttk.Combobox(campos_frame, textvariable=self.forma_pago, 
                                  values=opciones_pago, state="readonly", 
                                  font=("Segoe UI", 10), width=20)
        combo_pago.grid(row=1, column=1, sticky="w", padx=(10, 0))
        
        # Botón registrar venta
        self.modern_button(detalles_frame, text="✓ REGISTRAR VENTA", 
                          command=self.registrar_venta, color="#2ecc71", 
                          padx=40, pady=12).pack(pady=(20, 0))

    def crear_tab_compra(self, frame):
        """📦 Mejora Gabriel: Formulario mejorado para registro de compras a proveedores"""
        # Crear frame interno para poder usar bg
        inner_frame = tk.Frame(frame, bg="#f5f7fa")
        inner_frame.pack(expand=True, fill="both", padx=20, pady=20)
        
        # Título principal
        titulo = tk.Label(inner_frame, text="Registro de Compras a Proveedores", 
                         font=("Segoe UI", 18, "bold"), bg="#f5f7fa", fg="#2c3e50")
        titulo.pack(pady=(0, 20))
        
        # Frame principal del formulario
        form_frame = tk.LabelFrame(inner_frame, text=" Datos de la Compra ", 
                                   font=("Segoe UI", 12, "bold"), bg="white", 
                                   fg="#2c3e50", padx=30, pady=25, relief="flat", bd=2)
        form_frame.pack(fill="both", expand=True)
        
        # Grid para campos
        campos_grid = tk.Frame(form_frame, bg="white")
        campos_grid.pack(fill="x", pady=(0, 20))
        campos_grid.columnconfigure(1, weight=1)
        
        # ID Producto
        tk.Label(campos_grid, text="ID del Producto:", font=("Segoe UI", 10, "bold"), 
                bg="white", fg="#5a6c7d").grid(row=0, column=0, sticky="w", pady=(0, 15), padx=(0, 15))
        self.entry_compra_producto_id = tk.Entry(campos_grid, font=("Segoe UI", 11), 
                                                 bg="#ecf0f1", relief="flat", bd=2, width=20)
        self.entry_compra_producto_id.grid(row=0, column=1, sticky="w", pady=(0, 15), ipady=8)
        tk.Label(campos_grid, text="(Ver ID en búsqueda de productos)", 
                font=("Segoe UI", 9), bg="white", fg="#95a5a6").grid(row=0, column=2, sticky="w", padx=(10, 0))
        
        # Cantidad
        tk.Label(campos_grid, text="Cantidad:", font=("Segoe UI", 10, "bold"), 
                bg="white", fg="#5a6c7d").grid(row=1, column=0, sticky="w", pady=(0, 15), padx=(0, 15))
        self.entry_compra_cantidad = tk.Entry(campos_grid, font=("Segoe UI", 11), 
                                              bg="#ecf0f1", relief="flat", bd=2, width=20)
        self.entry_compra_cantidad.grid(row=1, column=1, sticky="w", pady=(0, 15), ipady=8)
        
        # Costo Unitario
        tk.Label(campos_grid, text="Costo Unitario ($):", font=("Segoe UI", 10, "bold"), 
                bg="white", fg="#5a6c7d").grid(row=2, column=0, sticky="w", pady=(0, 15), padx=(0, 15))
        self.entry_costo_unitario = tk.Entry(campos_grid, font=("Segoe UI", 11), 
                                             bg="#ecf0f1", relief="flat", bd=2, width=20)
        self.entry_costo_unitario.grid(row=2, column=1, sticky="w", pady=(0, 15), ipady=8)
        
        # Comprobante
        tk.Label(campos_grid, text="N° Comprobante:", font=("Segoe UI", 10, "bold"), 
                bg="white", fg="#5a6c7d").grid(row=3, column=0, sticky="w", padx=(0, 15))
        self.entry_comprobante = tk.Entry(campos_grid, font=("Segoe UI", 11), 
                                          bg="#ecf0f1", relief="flat", bd=2, width=35)
        self.entry_comprobante.grid(row=3, column=1, sticky="ew", ipady=8, columnspan=2)
        tk.Label(campos_grid, text="Ej: FACT-0001234, A-00012345", 
                font=("Segoe UI", 9), bg="white", fg="#95a5a6").grid(row=4, column=1, sticky="w", pady=(5, 0))
        
        # Botón registrar compra
        self.modern_button(form_frame, text="✓ REGISTRAR COMPRA", 
                          command=self.registrar_compra, color="#9b59b6", 
                          padx=40, pady=12).pack(pady=(10, 0))

    def crear_tab_productos(self, frame):
        """🛒 Mejora Gabriel: Panel de gestión de productos con búsqueda mejorada"""
        # Crear frame interno para poder usar bg
        inner_frame = tk.Frame(frame, bg="#f5f7fa")
        inner_frame.pack(expand=True, fill="both", padx=20, pady=20)
        
        # Título principal
        titulo = tk.Label(inner_frame, text="Gestión de Productos", 
                         font=("Segoe UI", 18, "bold"), bg="#f5f7fa", fg="#2c3e50")
        titulo.pack(pady=(0, 20))
        
        # ===== SECCIÓN 1: FORMULARIO DE NUEVO PRODUCTO =====
        form_frame = tk.LabelFrame(inner_frame, text=" Agregar Nuevo Producto ", 
                                   font=("Segoe UI", 12, "bold"), bg="white", 
                                   fg="#2c3e50", padx=25, pady=20, relief="flat", bd=2)
        form_frame.pack(fill="x", pady=(0, 15))
        
        # Grid para campos
        campos_grid = tk.Frame(form_frame, bg="white")
        campos_grid.pack(fill="x", pady=(0, 20))
        campos_grid.columnconfigure(1, weight=1)
        campos_grid.columnconfigure(3, weight=1)
        
        # Nombre del producto
        tk.Label(campos_grid, text="Nombre del Producto:", font=("Segoe UI", 10, "bold"), 
                bg="white", fg="#5a6c7d").grid(row=0, column=0, sticky="w", pady=(0, 15), padx=(0, 15))
        self.entry_producto_nombre = tk.Entry(campos_grid, font=("Segoe UI", 11), 
                                              bg="#ecf0f1", relief="flat", bd=2, width=40)
        self.entry_producto_nombre.grid(row=0, column=1, columnspan=3, sticky="ew", pady=(0, 15), ipady=8)
        
        # Precio Minorista
        tk.Label(campos_grid, text="Precio Minorista ($):", font=("Segoe UI", 10, "bold"), 
                bg="white", fg="#5a6c7d").grid(row=1, column=0, sticky="w", pady=(0, 15), padx=(0, 15))
        self.entry_precio_minorista = tk.Entry(campos_grid, font=("Segoe UI", 11), 
                                               bg="#ecf0f1", relief="flat", bd=2, width=15)
        self.entry_precio_minorista.grid(row=1, column=1, sticky="w", pady=(0, 15), ipady=8, padx=(0, 30))
        
        # Precio Mayorista
        tk.Label(campos_grid, text="Precio Mayorista ($):", font=("Segoe UI", 10, "bold"), 
                bg="white", fg="#5a6c7d").grid(row=1, column=2, sticky="w", pady=(0, 15), padx=(0, 15))
        self.entry_precio_mayorista = tk.Entry(campos_grid, font=("Segoe UI", 11), 
                                               bg="#ecf0f1", relief="flat", bd=2, width=15)
        self.entry_precio_mayorista.grid(row=1, column=3, sticky="w", pady=(0, 15), ipady=8)
        
        # Stock Inicial
        tk.Label(campos_grid, text="Stock Inicial:", font=("Segoe UI", 10, "bold"), 
                bg="white", fg="#5a6c7d").grid(row=2, column=0, sticky="w", padx=(0, 15))
        self.entry_stock_inicial = tk.Entry(campos_grid, font=("Segoe UI", 11), 
                                            bg="#ecf0f1", relief="flat", bd=2, width=15)
        self.entry_stock_inicial.grid(row=2, column=1, sticky="w", ipady=8)
        
        # Botón agregar producto
        self.modern_button(form_frame, text="✓ AGREGAR PRODUCTO", 
                          command=self.agregar_producto, color="#2ecc71", 
                          padx=40, pady=12).pack(pady=(10, 0))
        
        # ===== SECCIÓN 2: LISTA DE PRODUCTOS =====
        lista_frame = tk.LabelFrame(inner_frame, text=" Productos Registrados ", 
                                    font=("Segoe UI", 12, "bold"), bg="white", 
                                    fg="#2c3e50", padx=15, pady=15, relief="flat", bd=2)
        lista_frame.pack(fill="both", expand=True, pady=(0, 15))
        
        # Búsqueda y botones
        buscar_frame = tk.Frame(lista_frame, bg="white")
        buscar_frame.pack(fill="x", pady=(0, 10))
        
        tk.Label(buscar_frame, text="Buscar:", font=("Segoe UI", 10, "bold"), 
                bg="white", fg="#5a6c7d").pack(side="left", padx=5)
        self.entry_buscar_producto = tk.Entry(buscar_frame, font=("Segoe UI", 10), width=35,
                                              bg="#ecf0f1", relief="flat", bd=2)
        self.entry_buscar_producto.pack(side="left", padx=5, ipady=5)
        
        btn_buscar = tk.Button(buscar_frame, text="🔍 Buscar", command=self.buscar_productos_lista,
                              bg="#3498db", fg="white", font=("Segoe UI", 9, "bold"),
                              cursor="hand2", relief="flat", bd=0, padx=15, pady=5,
                              activebackground="#2980b9", activeforeground="white")
        btn_buscar.pack(side="left", padx=5)
        
        btn_ver_todos = tk.Button(buscar_frame, text="↻ Ver Todos", command=self.cargar_productos,
                                 bg="#f39c12", fg="white", font=("Segoe UI", 9, "bold"),
                                 cursor="hand2", relief="flat", bd=0, padx=15, pady=5,
                                 activebackground="#d68910", activeforeground="white")
        btn_ver_todos.pack(side="left", padx=5)
        
        btn_editar = tk.Button(buscar_frame, text="✏️ Editar", command=self.editar_producto,
                              bg="#9b59b6", fg="white", font=("Segoe UI", 9, "bold"),
                              cursor="hand2", relief="flat", bd=0, padx=15, pady=5,
                              activebackground="#8e44ad", activeforeground="white")
        btn_editar.pack(side="left", padx=5)
        
        # Efectos hover
        def on_enter_buscar(e):
            btn_buscar['bg'] = '#2980b9'
        def on_leave_buscar(e):
            btn_buscar['bg'] = '#3498db'
        btn_buscar.bind("<Enter>", on_enter_buscar)
        btn_buscar.bind("<Leave>", on_leave_buscar)
        
        def on_enter_todos(e):
            btn_ver_todos['bg'] = '#d68910'
        def on_leave_todos(e):
            btn_ver_todos['bg'] = '#f39c12'
        btn_ver_todos.bind("<Enter>", on_enter_todos)
        btn_ver_todos.bind("<Leave>", on_leave_todos)
        
        def on_enter_editar(e):
            btn_editar['bg'] = '#8e44ad'
        def on_leave_editar(e):
            btn_editar['bg'] = '#9b59b6'
        btn_editar.bind("<Enter>", on_enter_editar)
        btn_editar.bind("<Leave>", on_leave_editar)
        
        # Treeview para mostrar productos
        columns = ("ID", "Nombre", "P. Minorista", "P. Mayorista", "Stock")
        self.tree_productos = ttk.Treeview(lista_frame, columns=columns, show="headings", height=10)
        
        # Configurar columnas
        anchos = {"ID": 50, "Nombre": 300, "P. Minorista": 120, "P. Mayorista": 120, "Stock": 80}
        for col in columns:
            self.tree_productos.heading(col, text=col)
            self.tree_productos.column(col, width=anchos[col], anchor="center")
        
        # Scrollbar
        scrollbar_productos = ttk.Scrollbar(lista_frame, orient="vertical", command=self.tree_productos.yview)
        self.tree_productos.configure(yscrollcommand=scrollbar_productos.set)
        
        self.tree_productos.pack(side="left", fill="both", expand=True)
        scrollbar_productos.pack(side="right", fill="y")
        
        # Cargar productos al inicio
        self.cargar_productos()

    def crear_tab_cierre(self, frame):
        """💰 Mejora Gabriel: Sistema de caja mejorado con tracking de movimientos"""
        # Crear frame interno para poder usar bg
        inner_frame = tk.Frame(frame, bg="#f5f7fa")
        inner_frame.pack(expand=True, fill="both")
        frame = inner_frame
        
        # Frame contenedor principal con scroll
        main_container = tk.Frame(frame, bg="#f5f7fa")
        main_container.pack(expand=True, fill="both", padx=15, pady=15)
        
        # Título
        titulo = tk.Label(main_container, text="Gestión de Caja", 
                         font=("Segoe UI", 18, "bold"), bg="#f5f7fa", fg="#2c3e50")
        titulo.pack(pady=10)
        
        # ===== SECCIÓN DE APERTURA DE CAJA =====
        apertura_frame = tk.LabelFrame(main_container, text=" Apertura de Caja ", 
                                       font=("Segoe UI", 12, "bold"), bg="white", 
                                       fg="#2c3e50", padx=25, pady=20, relief="flat", bd=2)
        apertura_frame.pack(fill="x", padx=15, pady=10)
        
        # Estado de caja
        self.label_estado_caja = tk.Label(apertura_frame, text="", 
                                          font=("Segoe UI", 11), bg="white", fg="#2c3e50")
        self.label_estado_caja.pack(pady=(0, 15))
        
        # Frame para abrir caja
        self.frame_abrir_caja = tk.Frame(apertura_frame, bg="white")
        self.frame_abrir_caja.pack(fill="x")
        
        tk.Label(self.frame_abrir_caja, text="Monto Inicial ($):", 
                font=("Segoe UI", 10, "bold"), bg="white", fg="#5a6c7d").pack(anchor="w", pady=(0, 5))
        
        self.entry_monto_inicial = tk.Entry(self.frame_abrir_caja, font=("Segoe UI", 12), 
                                            bg="#ecf0f1", relief="flat", bd=2, width=20)
        self.entry_monto_inicial.pack(anchor="w", pady=(0, 15), ipady=8)
        
        self.btn_abrir_caja = tk.Button(self.frame_abrir_caja, text="🔓 Abrir Caja del Día", 
                                        bg="#2ecc71", fg="white", font=("Segoe UI", 11, "bold"),
                                        command=self.abrir_caja, cursor="hand2", 
                                        relief="flat", bd=0, padx=30, pady=10,
                                        activebackground="#27ae60", activeforeground="white")
        self.btn_abrir_caja.pack(anchor="w")
        
        # Efectos hover
        def on_enter_abrir(e):
            self.btn_abrir_caja['bg'] = '#27ae60'
        def on_leave_abrir(e):
            self.btn_abrir_caja['bg'] = '#2ecc71'
        self.btn_abrir_caja.bind("<Enter>", on_enter_abrir)
        self.btn_abrir_caja.bind("<Leave>", on_leave_abrir)
        
        # ===== SECCIÓN DE MOVIMIENTOS =====
        movimientos_frame = tk.LabelFrame(main_container, text=" Movimientos de Caja ", 
                                          font=("Segoe UI", 12, "bold"), bg="white", 
                                          fg="#2c3e50", padx=15, pady=15, relief="flat", bd=2)
        movimientos_frame.pack(fill="both", expand=True, padx=15, pady=10)
        
        # Botones de acción
        botones_frame = tk.Frame(movimientos_frame, bg="white")
        botones_frame.pack(fill="x", pady=(0, 10))
        
        self.modern_button(botones_frame, text="Agregar Retiro", 
                          command=self.agregar_retiro, color="#e74c3c", padx=15, pady=8).pack(side="left", padx=5)
        self.modern_button(botones_frame, text="Agregar Ingreso", 
                          command=self.agregar_ingreso, color="#3498db", padx=15, pady=8).pack(side="left", padx=5)
        self.modern_button(botones_frame, text="🔄 Actualizar", 
                          command=self.actualizar_vista_caja, color="#95a5a6", padx=15, pady=8).pack(side="left", padx=5)
        
        # Tabla de movimientos
        columns = ("Hora", "Tipo", "Concepto", "Monto", "Forma Pago", "Empleado")
        self.tree_movimientos = ttk.Treeview(movimientos_frame, columns=columns, show="headings", height=8)
        
        anchos = {"Hora": 80, "Tipo": 80, "Concepto": 200, "Monto": 100, "Forma Pago": 100, "Empleado": 150}
        for col in columns:
            self.tree_movimientos.heading(col, text=col)
            self.tree_movimientos.column(col, width=anchos.get(col, 100), anchor="center")
        
        scrollbar_mov = ttk.Scrollbar(movimientos_frame, orient="vertical", command=self.tree_movimientos.yview)
        self.tree_movimientos.configure(yscrollcommand=scrollbar_mov.set)
        
        self.tree_movimientos.pack(side="left", fill="both", expand=True, pady=(0, 10))
        scrollbar_mov.pack(side="right", fill="y", pady=(0, 10))
        
        # ===== RESUMEN DE CAJA =====
        resumen_frame = tk.Frame(movimientos_frame, bg="#ecf0f1", relief="flat", bd=2)
        resumen_frame.pack(fill="x", pady=10)
        
        self.label_resumen = tk.Label(resumen_frame, text="", font=("Segoe UI", 10), 
                                      bg="#ecf0f1", fg="#2c3e50", justify="left")
        self.label_resumen.pack(padx=15, pady=15)
        
        # Botón de cierre de caja
        self.btn_cerrar_caja = tk.Button(movimientos_frame, text="🔒 Cerrar Caja del Día", 
                                         command=self.cerrar_caja, bg="#f39c12", fg="white",
                                         font=("Segoe UI", 11, "bold"), cursor="hand2", 
                                         relief="flat", bd=0, padx=30, pady=10,
                                         activebackground="#d68910", activeforeground="white",
                                         state="disabled")
        self.btn_cerrar_caja.pack(pady=10)
        
        # Efectos hover cerrar
        def on_enter_cerrar(e):
            if self.btn_cerrar_caja['state'] != 'disabled':
                self.btn_cerrar_caja['bg'] = '#d68910'
        def on_leave_cerrar(e):
            if self.btn_cerrar_caja['state'] != 'disabled':
                self.btn_cerrar_caja['bg'] = '#f39c12'
        self.btn_cerrar_caja.bind("<Enter>", on_enter_cerrar)
        self.btn_cerrar_caja.bind("<Leave>", on_leave_cerrar)
        
        # Cargar estado inicial
        self.actualizar_vista_caja()

    def crear_tab_informe(self, frame):
        """📈 Mejora Gabriel: Generador de informes mensuales con interfaz simplificada"""
        # Crear frame interno para poder usar bg
        inner_frame = tk.Frame(frame, bg="#f5f7fa")
        inner_frame.pack(expand=True, fill="both")
        inner_frame.columnconfigure(0, weight=1)
        frame = inner_frame  # Reasignar para que el resto del código funcione

        self.modern_label(frame, text="Generar Informe Mensual de Ventas", font=("Segoe UI", 18, "bold"), bg="#f5f7fa", fg="#2c3e50").pack(pady=30)

        frame_fechas = tk.Frame(frame, bg="#f5f7fa")
        frame_fechas.pack(pady=20, fill="x", padx=100)

        for i in range(4):
            frame_fechas.columnconfigure(i, weight=1)

        self.modern_label(frame_fechas, text="Mes (1-12):", font=("Segoe UI", 10, "bold"), bg="#f5f7fa").grid(row=0, column=0, padx=5, sticky="e")
        self.entry_mes = tk.Entry(frame_fechas, font=("Segoe UI", 11), bg="white", relief="flat", bd=2)
        self.entry_mes.grid(row=0, column=1, padx=5, sticky="ew", ipady=5)

        self.modern_label(frame_fechas, text="Año (ej: 2025):", font=("Segoe UI", 10, "bold"), bg="#f5f7fa").grid(row=0, column=2, padx=5, sticky="e")
        self.entry_anio = tk.Entry(frame_fechas, font=("Segoe UI", 11), bg="white", relief="flat", bd=2)
        self.entry_anio.grid(row=0, column=3, padx=5, sticky="ew", ipady=5)

        self.modern_button(frame, text="📊 Generar Informe PDF", command=self.generar_informe_mensual, color="#9b59b6", padx=40, pady=15).pack(pady=30)

    def crear_tab_clientes(self, frame):
        """👥 Mejora Gabriel: Panel de gestión de clientes con búsqueda optimizada"""
        main_container = tk.Frame(frame, bg="#f5f7fa")
        main_container.pack(expand=True, fill="both", padx=15, pady=15)
        
        # Título
        titulo = tk.Label(main_container, text="Gestión de Clientes", 
                         font=("Segoe UI", 18, "bold"), bg="#f5f7fa", fg="#2c3e50")
        titulo.pack(pady=15)
        
        # Frame para formulario de nuevo cliente
        form_frame = tk.LabelFrame(main_container, text=" Agregar Nuevo Cliente ", 
                                   font=("Segoe UI", 12, "bold"), bg="white", 
                                   fg="#2c3e50", padx=25, pady=20, relief="flat", bd=2)
        form_frame.pack(fill="x", padx=15, pady=10)
        
        # Campos del formulario
        tk.Label(form_frame, text="Nombre:", font=("Segoe UI", 10, "bold"), 
                bg="white", fg="#5a6c7d").grid(row=0, column=0, sticky="e", padx=5, pady=8)
        self.entry_cliente_nombre = tk.Entry(form_frame, font=("Segoe UI", 11), width=30, 
                                             bg="#ecf0f1", relief="flat", bd=2)
        self.entry_cliente_nombre.grid(row=0, column=1, sticky="ew", padx=5, pady=8, ipady=6)
        
        tk.Label(form_frame, text="DNI/CUIT:", font=("Segoe UI", 10, "bold"), 
                bg="white", fg="#5a6c7d").grid(row=1, column=0, sticky="e", padx=5, pady=8)
        self.entry_cliente_dni = tk.Entry(form_frame, font=("Segoe UI", 11), width=30,
                                          bg="#ecf0f1", relief="flat", bd=2)
        self.entry_cliente_dni.grid(row=1, column=1, sticky="ew", padx=5, pady=8, ipady=6)
        
        tk.Label(form_frame, text="Tipo:", font=("Segoe UI", 10, "bold"), 
                bg="white", fg="#5a6c7d").grid(row=2, column=0, sticky="e", padx=5, pady=8)
        self.combo_cliente_tipo = ttk.Combobox(form_frame, values=["minorista", "mayorista"], 
                                               state="readonly", font=("Segoe UI", 10))
        self.combo_cliente_tipo.set("minorista")
        self.combo_cliente_tipo.grid(row=2, column=1, sticky="ew", padx=5, pady=8)
        
        tk.Label(form_frame, text="Cuenta Corriente:", font=("Segoe UI", 10, "bold"), 
                bg="white", fg="#5a6c7d").grid(row=3, column=0, sticky="e", padx=5, pady=8)
        self.var_cuenta_corriente = tk.BooleanVar(value=False)
        tk.Checkbutton(form_frame, text="Habilitar cuenta corriente", variable=self.var_cuenta_corriente,
                      bg="white", font=("Segoe UI", 10), fg="#2c3e50",
                      activebackground="white", activeforeground="#3498db",
                      selectcolor="white").grid(row=3, column=1, sticky="w", padx=5, pady=8)
        
        # Botón para agregar
        btn_agregar_cliente = tk.Button(form_frame, text="✓ Agregar Cliente", 
                                        bg="#2ecc71", fg="white", font=("Segoe UI", 11, "bold"),
                                        command=self.agregar_cliente, cursor="hand2", 
                                        relief="flat", bd=0, padx=30, pady=10,
                                        activebackground="#27ae60", activeforeground="white")
        btn_agregar_cliente.grid(row=4, column=0, columnspan=2, pady=20)
        
        # Efecto hover
        def on_enter(e):
            btn_agregar_cliente['bg'] = '#27ae60'
        def on_leave(e):
            btn_agregar_cliente['bg'] = '#2ecc71'
        btn_agregar_cliente.bind("<Enter>", on_enter)
        btn_agregar_cliente.bind("<Leave>", on_leave)
        
        form_frame.columnconfigure(1, weight=1)
        
        # Frame para lista de clientes
        lista_frame = tk.LabelFrame(main_container, text=" Clientes Registrados ", 
                                    font=("Segoe UI", 12, "bold"), bg="white", 
                                    fg="#2c3e50", padx=15, pady=15, relief="flat", bd=2)
        lista_frame.pack(fill="both", expand=True, padx=15, pady=10)
        
        # Búsqueda
        buscar_frame = tk.Frame(lista_frame, bg="white")
        buscar_frame.pack(fill="x", pady=(0, 10))
        
        tk.Label(buscar_frame, text="Buscar:", font=("Segoe UI", 10, "bold"), 
                bg="white", fg="#5a6c7d").pack(side="left", padx=5)
        self.entry_buscar_cliente = tk.Entry(buscar_frame, font=("Segoe UI", 10), width=35,
                                             bg="#ecf0f1", relief="flat", bd=2)
        self.entry_buscar_cliente.pack(side="left", padx=5, ipady=5)
        
        btn_buscar = tk.Button(buscar_frame, text="🔍 Buscar", command=self.buscar_clientes_lista,
                              bg="#3498db", fg="white", font=("Segoe UI", 9, "bold"),
                              cursor="hand2", relief="flat", bd=0, padx=15, pady=5,
                              activebackground="#2980b9", activeforeground="white")
        btn_buscar.pack(side="left", padx=5)
        
        btn_ver_todos = tk.Button(buscar_frame, text="↻ Ver Todos", command=self.cargar_clientes,
                                 bg="#f39c12", fg="white", font=("Segoe UI", 9, "bold"),
                                 cursor="hand2", relief="flat", bd=0, padx=15, pady=5,
                                 activebackground="#d68910", activeforeground="white")
        btn_ver_todos.pack(side="left", padx=5)
        
        # Efectos hover
        def on_enter_buscar(e):
            btn_buscar['bg'] = '#2980b9'
        def on_leave_buscar(e):
            btn_buscar['bg'] = '#3498db'
        btn_buscar.bind("<Enter>", on_enter_buscar)
        btn_buscar.bind("<Leave>", on_leave_buscar)
        
        def on_enter_todos(e):
            btn_ver_todos['bg'] = '#d68910'
        def on_leave_todos(e):
            btn_ver_todos['bg'] = '#f39c12'
        btn_ver_todos.bind("<Enter>", on_enter_todos)
        btn_ver_todos.bind("<Leave>", on_leave_todos)
        
        # Treeview para mostrar clientes
        columns = ("ID", "Nombre", "DNI/CUIT", "Tipo", "Cta.Cte", "Saldo")
        self.tree_clientes = ttk.Treeview(lista_frame, columns=columns, show="headings", height=8)
        
        # Configurar columnas
        anchos = {"ID": 50, "Nombre": 200, "DNI/CUIT": 120, "Tipo": 100, "Cta.Cte": 80, "Saldo": 100}
        for col in columns:
            self.tree_clientes.heading(col, text=col)
            self.tree_clientes.column(col, width=anchos[col], anchor="center")
        
        # Scrollbar
        scrollbar_clientes = ttk.Scrollbar(lista_frame, orient="vertical", command=self.tree_clientes.yview)
        self.tree_clientes.configure(yscrollcommand=scrollbar_clientes.set)
        
        self.tree_clientes.pack(side="left", fill="both", expand=True)
        scrollbar_clientes.pack(side="right", fill="y")
        
        # Cargar clientes al inicio
        self.cargar_clientes()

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
        # Verificar que se haya seleccionado un cliente
        if not hasattr(self, 'cliente_actual') or self.cliente_actual is None:
            messagebox.showerror("Error", "Primero busque y seleccione un cliente.")
            return

        # Crear una variable local para cliente_actual que esté garantizada como no None
        # Verificar explícitamente que no sea None
        if self.cliente_actual is None:
            messagebox.showerror("Error", "No se ha seleccionado un cliente válido.")
            return
            
        # Crear variable con tipo garantizado
        cliente_valido: Cliente = self.cliente_actual
            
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
        if forma_pago == "cuenta_corriente" and not cliente_valido.tiene_cuenta_corriente:
            messagebox.showerror("Error", "Este cliente no tiene habilitada la cuenta corriente.")
            return
            
        # Calcular precio y bonificación
        # Asegurarnos de que cliente_valido no sea None antes de usarlo
        if cliente_valido is None:
            messagebox.showerror("Error", "No se ha seleccionado un cliente válido.")
            return
        precio_unitario, total, bonificacion = calcular_precio_y_bonificacion(
            cliente_valido, producto, cantidad, forma_pago
        )

        # Registrar venta
        # Asegurarnos de que cliente_valido.id sea un int válido
        cliente_id = int(cliente_valido.id) if cliente_valido.id is not None else 0
        venta = Venta(
            cliente_id=cliente_id,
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
            nuevo_saldo = cliente_valido.saldo_cuenta + total
            cliente_valido.actualizar_saldo(nuevo_saldo)

        # Registrar movimiento en caja (solo si la caja está abierta y es efectivo o transferencia)
        if forma_pago in ["efectivo", "transferencia"] and Caja.caja_esta_abierta(hoy()):
            concepto = f"Venta #{venta_id} - {producto.nombre} x{cantidad}"
            Caja.registrar_movimiento(
                hoy(), "ingreso", concepto, total,
                self.empleado_logueado.nombre_completo,
                forma_pago=forma_pago,
                referencia=f"Venta-{venta_id}"
            )
        
        # Generar comprobante
        filename = generar_comprobante_venta(
            venta_id, cliente_valido.nombre, producto.nombre, cantidad, total, forma_pago, bonificacion, hoy()
        )

        messagebox.showinfo("Éxito", f"Venta registrada.\nComprobante: {filename}")

        # Resetear campos
        self.entry_cliente.delete(0, tk.END)
        self.entry_producto.delete(0, tk.END)
        self.entry_cantidad.delete(0, tk.END)
        self.listbox_productos.delete(0, tk.END)
        self.label_cliente.config(text="Cliente: -")

    def registrar_compra(self):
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
        compra_id = compra.guardar()



        # Actualizar stock
        nuevo_stock = producto.stock + cantidad
        Producto.actualizar_stock(producto_id, nuevo_stock)

        # Registrar egreso en caja (solo si está abierta)
        if Caja.caja_esta_abierta(hoy()):
            concepto = f"Compra - {producto.nombre} x{cantidad}"
            Caja.registrar_movimiento(
                hoy(), "egreso", concepto, total,
                self.empleado_logueado.nombre_completo,
                referencia=f"Compra-{compra_id}",
                observaciones=f"Comprobante: {comprobante}"
            )

        messagebox.showinfo("Éxito", f"Compra registrada. Stock actualizado: {nuevo_stock}")
        self.entry_compra_producto_id.delete(0, tk.END)
        self.entry_compra_cantidad.delete(0, tk.END)
        self.entry_costo_unitario.delete(0, tk.END)
        self.entry_comprobante.delete(0, tk.END)

    def abrir_caja(self):
        """Abre la caja del día con un monto inicial"""
        fecha = hoy()
        
        # Verificar si ya está abierta
        if Caja.caja_esta_abierta(fecha):
            messagebox.showwarning("Advertencia", "La caja ya está abierta para hoy.")
            return
        
        # Validar monto inicial
        try:
            monto_inicial = float(self.entry_monto_inicial.get().strip())
            if monto_inicial < 0:
                messagebox.showerror("Error", "El monto inicial no puede ser negativo.")
                return
        except ValueError:
            messagebox.showerror("Error", "Ingrese un monto válido.")
            return
        
        # Abrir caja
        try:
            Caja.abrir_caja(fecha, monto_inicial, self.empleado_logueado.nombre_completo)
            messagebox.showinfo("Éxito", f"Caja abierta correctamente con ${monto_inicial:.2f}")
            self.entry_monto_inicial.delete(0, tk.END)
            self.actualizar_vista_caja()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir la caja:\n{str(e)}")
    
    def actualizar_vista_caja(self):
        """Actualiza la vista de la caja con el estado actual"""
        fecha = hoy()
        caja_abierta = Caja.caja_esta_abierta(fecha)
        
        # Actualizar estado
        if caja_abierta:
            caja = Caja.obtener_estado_caja(fecha)
            self.label_estado_caja.config(
                text=f"✅ Caja ABIERTA | Monto inicial: ${caja[2]:.2f} | Apertura: {caja[8]} por {caja[10]}",
                fg="#27ae60"
            )
            self.frame_abrir_caja.pack_forget()
            self.btn_cerrar_caja.config(state="normal")
        else:
            self.label_estado_caja.config(text="❌ Caja CERRADA", fg="#e74c3c")
            self.frame_abrir_caja.pack(fill="x")
            self.btn_cerrar_caja.config(state="disabled")
        
        # Cargar movimientos
        self.tree_movimientos.delete(*self.tree_movimientos.get_children())
        movimientos = Caja.obtener_movimientos(fecha)
        
        for mov in movimientos:
            _, hora, tipo, concepto, monto, forma_pago, referencia, empleado, obs = mov
            tipo_texto = "INGRESO" if tipo == "ingreso" else "EGRESO"
            color_tag = "ingreso" if tipo == "ingreso" else "egreso"
            
            self.tree_movimientos.insert("", "end", values=(
                hora,
                tipo_texto,
                concepto,
                f"${monto:.2f}",
                forma_pago or "-",
                empleado
            ), tags=(color_tag,))
        
        # Configurar colores
        self.tree_movimientos.tag_configure("ingreso", foreground="#27ae60")
        self.tree_movimientos.tag_configure("egreso", foreground="#e74c3c")
        
        # Calcular y mostrar resumen
        if caja_abierta:
            caja = Caja.obtener_estado_caja(fecha)
            monto_inicial = caja[2]
            total_ingresos, total_egresos = Caja.calcular_totales(fecha)
            saldo_esperado = total_ingresos - total_egresos
            
            resumen = f"Monto Inicial: ${monto_inicial:.2f}\n"
            resumen += f"Total Ingresos: ${total_ingresos:.2f}\n"
            resumen += f"Total Egresos: ${total_egresos:.2f}\n"
            resumen += f"Saldo Esperado: ${saldo_esperado:.2f}"
            
            self.label_resumen.config(text=resumen)
        else:
            self.label_resumen.config(text="No hay caja abierta")
    
    def agregar_retiro(self):
        """Agrega un retiro manual de efectivo"""
        fecha = hoy()
        
        if not Caja.caja_esta_abierta(fecha):
            messagebox.showwarning("Advertencia", "Debe abrir la caja primero.")
            return
        
        # Crear ventana de diálogo
        dialog = tk.Toplevel(self.root)
        dialog.title("Agregar Retiro")
        dialog.geometry("400x300")
        dialog.configure(bg="white")
        dialog.resizable(False, False)
        
        # Centrar
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (200)
        y = (dialog.winfo_screenheight() // 2) - (150)
        dialog.geometry(f'400x300+{x}+{y}')
        
        tk.Label(dialog, text="Registrar Retiro de Efectivo", 
                font=("Segoe UI", 14, "bold"), bg="white", fg="#2c3e50").pack(pady=15)
        
        tk.Label(dialog, text="Monto ($):", font=("Segoe UI", 10, "bold"), 
                bg="white", fg="#5a6c7d").pack(anchor="w", padx=30, pady=(10, 5))
        entry_monto = tk.Entry(dialog, font=("Segoe UI", 12), bg="#ecf0f1", relief="flat", bd=2)
        entry_monto.pack(fill="x", padx=30, ipady=8)
        
        tk.Label(dialog, text="Concepto:", font=("Segoe UI", 10, "bold"), 
                bg="white", fg="#5a6c7d").pack(anchor="w", padx=30, pady=(10, 5))
        entry_concepto = tk.Entry(dialog, font=("Segoe UI", 12), bg="#ecf0f1", relief="flat", bd=2)
        entry_concepto.pack(fill="x", padx=30, ipady=8)
        entry_concepto.insert(0, "Retiro de efectivo")
        
        def guardar_retiro():
            try:
                monto = float(entry_monto.get().strip())
                concepto = entry_concepto.get().strip()
                
                if monto <= 0:
                    messagebox.showerror("Error", "El monto debe ser mayor a 0.")
                    return
                
                if not concepto:
                    messagebox.showerror("Error", "Debe ingresar un concepto.")
                    return
                
                Caja.registrar_movimiento(
                    fecha, "egreso", concepto, monto, 
                    self.empleado_logueado.nombre_completo,
                    forma_pago="efectivo"
                )
                
                messagebox.showinfo("Éxito", f"Retiro de ${monto:.2f} registrado correctamente.")
                dialog.destroy()
                self.actualizar_vista_caja()
            except ValueError:
                messagebox.showerror("Error", "Ingrese un monto válido.")
        
        tk.Button(dialog, text="Registrar Retiro", command=guardar_retiro,
                 bg="#e74c3c", fg="white", font=("Segoe UI", 11, "bold"),
                 cursor="hand2", relief="flat", bd=0, padx=30, pady=10).pack(pady=20)
    
    def agregar_ingreso(self):
        """Agrega un ingreso manual"""
        fecha = hoy()
        
        if not Caja.caja_esta_abierta(fecha):
            messagebox.showwarning("Advertencia", "Debe abrir la caja primero.")
            return
        
        # Crear ventana de diálogo
        dialog = tk.Toplevel(self.root)
        dialog.title("Agregar Ingreso")
        dialog.geometry("400x300")
        dialog.configure(bg="white")
        dialog.resizable(False, False)
        
        # Centrar
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (200)
        y = (dialog.winfo_screenheight() // 2) - (150)
        dialog.geometry(f'400x300+{x}+{y}')
        
        tk.Label(dialog, text="Registrar Ingreso", 
                font=("Segoe UI", 14, "bold"), bg="white", fg="#2c3e50").pack(pady=15)
        
        tk.Label(dialog, text="Monto ($):", font=("Segoe UI", 10, "bold"), 
                bg="white", fg="#5a6c7d").pack(anchor="w", padx=30, pady=(10, 5))
        entry_monto = tk.Entry(dialog, font=("Segoe UI", 12), bg="#ecf0f1", relief="flat", bd=2)
        entry_monto.pack(fill="x", padx=30, ipady=8)
        
        tk.Label(dialog, text="Concepto:", font=("Segoe UI", 10, "bold"), 
                bg="white", fg="#5a6c7d").pack(anchor="w", padx=30, pady=(10, 5))
        entry_concepto = tk.Entry(dialog, font=("Segoe UI", 12), bg="#ecf0f1", relief="flat", bd=2)
        entry_concepto.pack(fill="x", padx=30, ipady=8)
        entry_concepto.insert(0, "Ingreso varios")
        
        def guardar_ingreso():
            try:
                monto = float(entry_monto.get().strip())
                concepto = entry_concepto.get().strip()
                
                if monto <= 0:
                    messagebox.showerror("Error", "El monto debe ser mayor a 0.")
                    return
                
                if not concepto:
                    messagebox.showerror("Error", "Debe ingresar un concepto.")
                    return
                
                Caja.registrar_movimiento(
                    fecha, "ingreso", concepto, monto, 
                    self.empleado_logueado.nombre_completo,
                    forma_pago="efectivo"
                )
                
                messagebox.showinfo("Éxito", f"Ingreso de ${monto:.2f} registrado correctamente.")
                dialog.destroy()
                self.actualizar_vista_caja()
            except ValueError:
                messagebox.showerror("Error", "Ingrese un monto válido.")
        
        tk.Button(dialog, text="Registrar Ingreso", command=guardar_ingreso,
                 bg="#3498db", fg="white", font=("Segoe UI", 11, "bold"),
                 cursor="hand2", relief="flat", bd=0, padx=30, pady=10).pack(pady=20)
    
    def cerrar_caja(self):
        """Cierra la caja del día"""
        fecha = hoy()
        
        if not Caja.caja_esta_abierta(fecha):
            messagebox.showwarning("Advertencia", "La caja no está abierta.")
            return
        
        # Obtener datos antes de cerrar
        caja = Caja.obtener_estado_caja(fecha)
        monto_inicial = caja[2]
        total_ingresos, total_egresos = Caja.calcular_totales(fecha)
        saldo_final = total_ingresos - total_egresos
        
        # Confirmar cierre
        respuesta = messagebox.askyesno("Confirmar Cierre", 
                                        "¿Está seguro que desea cerrar la caja?\n\nEsta acción no se puede deshacer.")
        if not respuesta:
            return
        
        try:
            from datetime import datetime as dt
            hora_actual = dt.now().strftime('%H:%M:%S')
            
            conn = get_connection()
            c = conn.cursor()
            c.execute('''UPDATE cierres_caja 
                        SET estado = 'cerrada', hora_cierre = ?, empleado_cierre = ?
                        WHERE fecha = ?''',
                     (hora_actual, self.empleado_logueado.nombre_completo, fecha))
            conn.commit()
            conn.close()
            
            # Mostrar resumen de cierre
            self.mostrar_resumen_cierre(fecha, monto_inicial, total_ingresos, total_egresos, saldo_final, hora_actual)
            self.actualizar_vista_caja()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cerrar la caja:\n{str(e)}")
    
    def mostrar_resumen_cierre(self, fecha, monto_inicial, total_ingresos, total_egresos, saldo_final, hora_cierre):
        """Muestra un resumen detallado del cierre de caja"""
        # Crear ventana de resumen
        resumen_window = tk.Toplevel(self.root)
        resumen_window.title("Resumen de Cierre de Caja")
        resumen_window.geometry("600x700")
        resumen_window.configure(bg="white")
        resumen_window.resizable(False, False)
        
        # Centrar ventana
        resumen_window.update_idletasks()
        x = (resumen_window.winfo_screenwidth() // 2) - (300)
        y = (resumen_window.winfo_screenheight() // 2) - (350)
        resumen_window.geometry(f'600x700+{x}+{y}')
        
        # Header
        header = tk.Frame(resumen_window, bg="#2c3e50", height=80)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(header, text="🔒 CIERRE DE CAJA", 
                font=("Segoe UI", 18, "bold"), bg="#2c3e50", fg="white").pack(pady=25)
        
        # Contenido
        content = tk.Frame(resumen_window, bg="white", padx=30, pady=20)
        content.pack(fill="both", expand=True)
        
        # Fecha y hora
        info_frame = tk.Frame(content, bg="#ecf0f1", relief="flat", bd=2)
        info_frame.pack(fill="x", pady=(0, 20))
        
        tk.Label(info_frame, text=f"Fecha: {fecha}", 
                font=("Segoe UI", 11), bg="#ecf0f1", fg="#2c3e50").pack(pady=5)
        tk.Label(info_frame, text=f"Hora de cierre: {hora_cierre}", 
                font=("Segoe UI", 11), bg="#ecf0f1", fg="#2c3e50").pack(pady=5)
        tk.Label(info_frame, text=f"Cerrado por: {self.empleado_logueado.nombre_completo}", 
                font=("Segoe UI", 11), bg="#ecf0f1", fg="#2c3e50").pack(pady=5)
        
        # Separador
        tk.Frame(content, bg="#bdc3c7", height=2).pack(fill="x", pady=15)
        
        # Resumen financiero
        tk.Label(content, text="RESUMEN FINANCIERO", 
                font=("Segoe UI", 14, "bold"), bg="white", fg="#2c3e50").pack(pady=10)
        
        # Frame para los montos
        montos_frame = tk.Frame(content, bg="white")
        montos_frame.pack(fill="x", pady=10)
        
        # Monto inicial
        self.crear_linea_resumen(montos_frame, "Monto Inicial:", f"${monto_inicial:.2f}", "#3498db")
        
        # Separador
        tk.Frame(montos_frame, bg="#ecf0f1", height=1).pack(fill="x", pady=10)
        
        # Total ingresos
        self.crear_linea_resumen(montos_frame, "Total Ingresos:", f"${total_ingresos:.2f}", "#27ae60")
        
        # Total egresos
        self.crear_linea_resumen(montos_frame, "Total Egresos:", f"${total_egresos:.2f}", "#e74c3c")
        
        # Separador grueso
        tk.Frame(montos_frame, bg="#2c3e50", height=2).pack(fill="x", pady=15)
        
        # Saldo final (destacado)
        saldo_frame = tk.Frame(montos_frame, bg="#f39c12" if saldo_final >= 0 else "#e74c3c", 
                               relief="flat", bd=0)
        saldo_frame.pack(fill="x", pady=5)
        
        tk.Label(saldo_frame, text="SALDO FINAL:", 
                font=("Segoe UI", 16, "bold"), bg=saldo_frame["bg"], fg="white").pack(side="left", padx=15, pady=15)
        tk.Label(saldo_frame, text=f"${saldo_final:.2f}", 
                font=("Segoe UI", 16, "bold"), bg=saldo_frame["bg"], fg="white").pack(side="right", padx=15, pady=15)
        
        # Desglose por forma de pago
        tk.Label(content, text="DESGLOSE POR FORMA DE PAGO", 
                font=("Segoe UI", 12, "bold"), bg="white", fg="#2c3e50").pack(pady=(20, 10))
        
        desglose_frame = tk.Frame(content, bg="#ecf0f1", relief="flat", bd=2)
        desglose_frame.pack(fill="x", pady=10)
        
        # Obtener totales por forma de pago
        conn = get_connection()
        c = conn.cursor()
        c.execute('''SELECT forma_pago, SUM(monto) 
                     FROM movimientos_caja 
                     WHERE fecha = ? AND tipo = 'ingreso' AND forma_pago IS NOT NULL
                     GROUP BY forma_pago''', (fecha,))
        formas_pago = c.fetchall()
        conn.close()
        
        if formas_pago:
            for forma, total in formas_pago:
                fp_frame = tk.Frame(desglose_frame, bg="#ecf0f1")
                fp_frame.pack(fill="x", padx=10, pady=5)
                tk.Label(fp_frame, text=f"  • {forma.capitalize()}: ", 
                        font=("Segoe UI", 10), bg="#ecf0f1", fg="#5a6c7d").pack(side="left")
                tk.Label(fp_frame, text=f"${total:.2f}", 
                        font=("Segoe UI", 10, "bold"), bg="#ecf0f1", fg="#27ae60").pack(side="right", padx=10)
        else:
            tk.Label(desglose_frame, text="No hay ingresos registrados", 
                    font=("Segoe UI", 10), bg="#ecf0f1", fg="#95a5a6").pack(pady=10)
        
        # Botones
        btn_frame = tk.Frame(content, bg="white")
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="✓ Aceptar", command=resumen_window.destroy,
                 bg="#27ae60", fg="white", font=("Segoe UI", 11, "bold"),
                 cursor="hand2", relief="flat", bd=0, padx=40, pady=12).pack()
    
    def crear_linea_resumen(self, parent, label, valor, color):
        """Crea una línea de resumen con label y valor"""
        linea = tk.Frame(parent, bg="white")
        linea.pack(fill="x", pady=5)
        
        tk.Label(linea, text=label, 
                font=("Segoe UI", 12), bg="white", fg="#5a6c7d").pack(side="left")
        tk.Label(linea, text=valor, 
                font=("Segoe UI", 12, "bold"), bg="white", fg=color).pack(side="right")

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

    def crear_tab_empleados(self, frame):
        """Pestaña de gestión de empleados (solo para admin)"""
        # Frame principal con scroll
        main_container = tk.Frame(frame, bg="#f5f7fa")
        main_container.pack(expand=True, fill="both", padx=15, pady=15)
        
        # Título
        titulo = tk.Label(main_container, text="Gestión de Empleados", 
                         font=("Segoe UI", 18, "bold"), bg="#f5f7fa", fg="#2c3e50")
        titulo.pack(pady=15)
        
        # Frame para formulario de nuevo empleado
        form_frame = tk.LabelFrame(main_container, text=" Agregar Nuevo Empleado ", 
                                   font=("Segoe UI", 12, "bold"), bg="white", 
                                   fg="#2c3e50", padx=25, pady=20, relief="flat", bd=2)
        form_frame.pack(fill="x", padx=15, pady=10)
        
        # Grid para el formulario
        campos = [
            ("Nombre Completo:", "entry_emp_nombre"),
            ("DNI:", "entry_emp_dni"),
            ("Teléfono:", "entry_emp_telefono"),
            ("Email:", "entry_emp_email"),
            ("Usuario:", "entry_emp_usuario"),
            ("Contraseña:", "entry_emp_clave"),
        ]
        
        row = 0
        for label_text, attr_name in campos:
            tk.Label(form_frame, text=label_text, font=("Segoe UI", 10, "bold"), 
                    bg="white", fg="#5a6c7d").grid(row=row, column=0, sticky="e", padx=5, pady=8)
            entry = tk.Entry(form_frame, font=("Segoe UI", 11), width=30,
                           bg="#ecf0f1", relief="flat", bd=2)
            entry.grid(row=row, column=1, sticky="ew", padx=5, pady=8, ipady=6)
            setattr(self, attr_name, entry)
            row += 1
        
        # Rol (combobox)
        tk.Label(form_frame, text="Rol:", font=("Segoe UI", 10, "bold"), 
                bg="white", fg="#5a6c7d").grid(row=row, column=0, sticky="e", padx=5, pady=8)
        self.combo_emp_rol = ttk.Combobox(form_frame, values=["empleado", "admin"], 
                                          state="readonly", font=("Segoe UI", 10))
        self.combo_emp_rol.set("empleado")
        self.combo_emp_rol.grid(row=row, column=1, sticky="ew", padx=5, pady=8)
        
        # Botón para agregar
        btn_agregar = tk.Button(form_frame, text="✓ Agregar Empleado", 
                               bg="#2ecc71", fg="white", font=("Segoe UI", 11, "bold"),
                               command=self.agregar_empleado, cursor="hand2", 
                               relief="flat", bd=0, padx=30, pady=10,
                               activebackground="#27ae60", activeforeground="white")
        btn_agregar.grid(row=row+1, column=0, columnspan=2, pady=20)
        
        # Efecto hover
        def on_enter(e):
            btn_agregar['bg'] = '#27ae60'
        def on_leave(e):
            btn_agregar['bg'] = '#2ecc71'
        btn_agregar.bind("<Enter>", on_enter)
        btn_agregar.bind("<Leave>", on_leave)
        
        form_frame.columnconfigure(1, weight=1)
        
        # Frame para lista de empleados
        lista_frame = tk.LabelFrame(main_container, text=" Empleados Registrados ", 
                                    font=("Segoe UI", 12, "bold"), bg="white", 
                                    fg="#2c3e50", padx=15, pady=15, relief="flat", bd=2)
        lista_frame.pack(fill="both", expand=True, padx=15, pady=10)
        
        # Treeview para mostrar empleados
        columns = ("ID", "Nombre", "DNI", "Usuario", "Rol", "Estado")
        self.tree_empleados = ttk.Treeview(lista_frame, columns=columns, show="headings", height=10)
        
        # Configurar columnas
        anchos = {"ID": 50, "Nombre": 200, "DNI": 100, "Usuario": 120, "Rol": 80, "Estado": 80}
        for col in columns:
            self.tree_empleados.heading(col, text=col)
            self.tree_empleados.column(col, width=anchos[col], anchor="center")
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(lista_frame, orient="vertical", command=self.tree_empleados.yview)
        self.tree_empleados.configure(yscrollcommand=scrollbar.set)
        
        self.tree_empleados.pack(side="left", fill="both", expand=True, pady=(0, 10))
        scrollbar.pack(side="right", fill="y", pady=(0, 10))
        
        # Botón para refrescar lista
        btn_refrescar = tk.Button(lista_frame, text="🔄 Refrescar Lista", 
                                 command=self.cargar_empleados, bg="#3498db", fg="white",
                                 font=("Segoe UI", 10, "bold"), cursor="hand2",
                                 relief="flat", bd=0, padx=20, pady=8,
                                 activebackground="#2980b9", activeforeground="white")
        btn_refrescar.pack(pady=5)
        
        # Efecto hover
        def on_enter_refrescar(e):
            btn_refrescar['bg'] = '#2980b9'
        def on_leave_refrescar(e):
            btn_refrescar['bg'] = '#3498db'
        btn_refrescar.bind("<Enter>", on_enter_refrescar)
        btn_refrescar.bind("<Leave>", on_leave_refrescar)
        
        # Cargar empleados al inicio
        self.cargar_empleados()
    
    def agregar_empleado(self):
        """Agrega un nuevo empleado al sistema"""
        # Obtener datos del formulario
        nombre = self.entry_emp_nombre.get().strip()
        dni = self.entry_emp_dni.get().strip()
        telefono = self.entry_emp_telefono.get().strip()
        email = self.entry_emp_email.get().strip()
        usuario = self.entry_emp_usuario.get().strip()
        clave = self.entry_emp_clave.get().strip()
        rol = self.combo_emp_rol.get()
        
        # Validaciones
        if not nombre or not dni or not usuario or not clave:
            messagebox.showerror("Error", "Los campos Nombre, DNI, Usuario y Contraseña son obligatorios.")
            return
        
        if len(dni) < 7 or len(dni) > 8:
            messagebox.showerror("Error", "El DNI debe tener 7 u 8 dígitos.")
            return
        
        if len(usuario) < 4:
            messagebox.showerror("Error", "El usuario debe tener al menos 4 caracteres.")
            return
        
        if len(clave) < 4:
            messagebox.showerror("Error", "La contraseña debe tener al menos 4 caracteres.")
            return
        
        # Verificar que no exista el usuario o DNI
        if Empleado.existe_usuario(usuario):
            messagebox.showerror("Error", f"El usuario '{usuario}' ya existe.")
            return
        
        if Empleado.existe_dni(dni):
            messagebox.showerror("Error", f"El DNI '{dni}' ya está registrado.")
            return
        
        # Crear empleado
        try:
            nuevo_empleado = Empleado(
                nombre_completo=nombre,
                dni=dni,
                telefono=telefono or "-",
                email=email or "-",
                usuario=usuario,
                clave=clave,
                rol=rol,
                activo=True,
                fecha_creacion=hoy()
            )
            
            empleado_id = nuevo_empleado.guardar()
            
            messagebox.showinfo("Éxito", 
                              f"Empleado agregado correctamente.\n\n"
                              f"ID: {empleado_id}\n"
                              f"Nombre: {nombre}\n"
                              f"Usuario: {usuario}\n"
                              f"Rol: {rol.upper()}")
            
            # Limpiar formulario
            self.entry_emp_nombre.delete(0, tk.END)
            self.entry_emp_dni.delete(0, tk.END)
            self.entry_emp_telefono.delete(0, tk.END)
            self.entry_emp_email.delete(0, tk.END)
            self.entry_emp_usuario.delete(0, tk.END)
            self.entry_emp_clave.delete(0, tk.END)
            self.combo_emp_rol.set("empleado")
            
            # Recargar lista
            self.cargar_empleados()
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo agregar el empleado:\n{str(e)}")
    
    def cargar_empleados(self):
        """Carga la lista de empleados en el TreeView"""
        # Limpiar tabla
        for item in self.tree_empleados.get_children():
            self.tree_empleados.delete(item)
        
        # Obtener empleados
        empleados = Empleado.obtener_todos()
        
        # Insertar en tabla
        for emp in empleados:
            estado = "Activo" if emp.activo else "Inactivo"
            self.tree_empleados.insert("", "end", values=(
                emp.id,
                emp.nombre_completo,
                emp.dni,
                emp.usuario,
                emp.rol.upper(),
                estado
            ))
    
    def agregar_cliente(self):
        """Agrega un nuevo cliente al sistema"""
        nombre = self.entry_cliente_nombre.get().strip()
        dni_cuit = self.entry_cliente_dni.get().strip()
        tipo = self.combo_cliente_tipo.get()
        tiene_cuenta = self.var_cuenta_corriente.get()
        
        # Validaciones
        if not nombre or not dni_cuit:
            messagebox.showerror("Error", "Los campos Nombre y DNI/CUIT son obligatorios.")
            return
        
        if len(dni_cuit) < 7:
            messagebox.showerror("Error", "El DNI/CUIT debe tener al menos 7 caracteres.")
            return
        
        # Verificar que no exista el DNI/CUIT
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM clientes WHERE dni_cuit = ?", (dni_cuit,))
        if c.fetchone()[0] > 0:
            conn.close()
            messagebox.showerror("Error", f"El DNI/CUIT '{dni_cuit}' ya está registrado.")
            return
        
        # Insertar cliente
        try:
            c.execute('''INSERT INTO clientes (nombre, dni_cuit, tipo, tiene_cuenta_corriente, saldo_cuenta)
                        VALUES (?, ?, ?, ?, ?)''',
                     (nombre, dni_cuit, tipo, 1 if tiene_cuenta else 0, 0.0))
            cliente_id = c.lastrowid
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Éxito", 
                              f"Cliente agregado correctamente.\n\n"
                              f"ID: {cliente_id}\n"
                              f"Nombre: {nombre}\n"
                              f"Tipo: {tipo.upper()}")
            
            # Limpiar formulario
            self.entry_cliente_nombre.delete(0, tk.END)
            self.entry_cliente_dni.delete(0, tk.END)
            self.combo_cliente_tipo.set("minorista")
            self.var_cuenta_corriente.set(False)
            
            # Recargar lista
            self.cargar_clientes()
            
        except Exception as e:
            conn.close()
            messagebox.showerror("Error", f"No se pudo agregar el cliente:\n{str(e)}")
    
    def cargar_clientes(self):
        """Carga la lista de clientes en el TreeView"""
        # Limpiar tabla
        for item in self.tree_clientes.get_children():
            self.tree_clientes.delete(item)
        
        # Obtener clientes
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT * FROM clientes ORDER BY id DESC")
        clientes = c.fetchall()
        conn.close()
        
        # Insertar en tabla
        for cliente in clientes:
            id_cliente, nombre, dni_cuit, tipo, tiene_cta, saldo = cliente
            cta_cte = "Sí" if tiene_cta else "No"
            self.tree_clientes.insert("", "end", values=(
                id_cliente,
                nombre,
                dni_cuit,
                tipo.upper(),
                cta_cte,
                f"${saldo:.2f}"
            ))
    
    def buscar_clientes_lista(self):
        """Busca clientes por nombre o DNI/CUIT"""
        query = self.entry_buscar_cliente.get().strip()
        
        if not query:
            messagebox.showwarning("Advertencia", "Ingrese un término de búsqueda.")
            return
        
        # Limpiar tabla
        for item in self.tree_clientes.get_children():
            self.tree_clientes.delete(item)
        
        # Buscar clientes
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT * FROM clientes WHERE nombre LIKE ? OR dni_cuit LIKE ? ORDER BY id DESC",
                 (f"%{query}%", f"%{query}%"))
        clientes = c.fetchall()
        conn.close()
        
        if not clientes:
            messagebox.showinfo("Sin resultados", "No se encontraron clientes con ese criterio.")
            return
        
        # Insertar en tabla
        for cliente in clientes:
            id_cliente, nombre, dni_cuit, tipo, tiene_cta, saldo = cliente
            cta_cte = "Sí" if tiene_cta else "No"
            self.tree_clientes.insert("", "end", values=(
                id_cliente,
                nombre,
                dni_cuit,
                tipo.upper(),
                cta_cte,
                f"${saldo:.2f}"
            ))
    
    def agregar_producto(self):
        """Agrega un nuevo producto al sistema"""
        nombre = self.entry_producto_nombre.get().strip()
        precio_minorista_str = self.entry_precio_minorista.get().strip()
        precio_mayorista_str = self.entry_precio_mayorista.get().strip()
        stock_str = self.entry_stock_inicial.get().strip()
        
        # Validaciones
        if not nombre:
            messagebox.showerror("Error", "El nombre del producto es obligatorio.")
            return
        
        try:
            precio_minorista = float(precio_minorista_str)
            precio_mayorista = float(precio_mayorista_str)
            stock = int(stock_str)
            
            if precio_minorista <= 0 or precio_mayorista <= 0:
                messagebox.showerror("Error", "Los precios deben ser mayores a 0.")
                return
            
            if stock < 0:
                messagebox.showerror("Error", "El stock no puede ser negativo.")
                return
            
            if precio_mayorista > precio_minorista:
                respuesta = messagebox.askyesno("Advertencia", 
                    "El precio mayorista es mayor al minorista.\n¿Desea continuar de todas formas?")
                if not respuesta:
                    return
            
        except ValueError:
            messagebox.showerror("Error", "Verifique que los valores numéricos sean correctos.")
            return
        
        # Verificar si el producto ya existe
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM productos WHERE nombre = ?", (nombre,))
        if c.fetchone()[0] > 0:
            conn.close()
            messagebox.showerror("Error", f"Ya existe un producto con el nombre '{nombre}'.")
            return
        
        # Insertar producto
        try:
            c.execute('''INSERT INTO productos (nombre, precio_minorista, precio_mayorista, stock)
                        VALUES (?, ?, ?, ?)''',
                     (nombre, precio_minorista, precio_mayorista, stock))
            producto_id = c.lastrowid
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Éxito", 
                              f"Producto agregado correctamente.\n\n"
                              f"ID: {producto_id}\n"
                              f"Nombre: {nombre}\n"
                              f"Precio Minorista: ${precio_minorista:.2f}\n"
                              f"Precio Mayorista: ${precio_mayorista:.2f}\n"
                              f"Stock: {stock}")
            
            # Limpiar formulario
            self.entry_producto_nombre.delete(0, tk.END)
            self.entry_precio_minorista.delete(0, tk.END)
            self.entry_precio_mayorista.delete(0, tk.END)
            self.entry_stock_inicial.delete(0, tk.END)
            
            # Recargar lista
            self.cargar_productos()
            
        except Exception as e:
            conn.close()
            messagebox.showerror("Error", f"No se pudo agregar el producto:\n{str(e)}")
    
    def cargar_productos(self):
        """Carga la lista de productos en el TreeView"""
        # Limpiar tabla
        for item in self.tree_productos.get_children():
            self.tree_productos.delete(item)
        
        # Obtener productos
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT * FROM productos ORDER BY id DESC")
        productos = c.fetchall()
        conn.close()
        
        # Insertar en tabla
        for producto in productos:
            id_prod, nombre, precio_min, precio_may, stock = producto
            self.tree_productos.insert("", "end", values=(
                id_prod,
                nombre,
                f"${precio_min:.2f}",
                f"${precio_may:.2f}",
                stock
            ))
    
    def buscar_productos_lista(self):
        """Busca productos por nombre o ID"""
        query = self.entry_buscar_producto.get().strip()
        
        if not query:
            messagebox.showwarning("Advertencia", "Ingrese un término de búsqueda.")
            return
        
        # Limpiar tabla
        for item in self.tree_productos.get_children():
            self.tree_productos.delete(item)
        
        # Buscar productos
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT * FROM productos WHERE nombre LIKE ? OR id = ? ORDER BY id DESC",
                 (f"%{query}%", query if query.isdigit() else -1))
        productos = c.fetchall()
        conn.close()
        
        if not productos:
            messagebox.showinfo("Sin resultados", "No se encontraron productos con ese criterio.")
            return
        
        # Insertar en tabla
        for producto in productos:
            id_prod, nombre, precio_min, precio_may, stock = producto
            self.tree_productos.insert("", "end", values=(
                id_prod,
                nombre,
                f"${precio_min:.2f}",
                f"${precio_may:.2f}",
                stock
            ))
    
    def editar_producto(self):
        """Edita el producto seleccionado"""
        seleccion = self.tree_productos.selection()
        
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione un producto de la lista.")
            return
        
        # Obtener datos del producto seleccionado
        item = self.tree_productos.item(seleccion[0])
        valores = item['values']
        producto_id = valores[0]
        nombre_actual = valores[1]
        precio_min_actual = float(valores[2].replace('$', ''))
        precio_may_actual = float(valores[3].replace('$', ''))
        stock_actual = valores[4]
        
        # Crear ventana de edición
        edit_window = tk.Toplevel(self.root)
        edit_window.title("Editar Producto")
        edit_window.geometry("600x500")
        edit_window.configure(bg="white")
        edit_window.resizable(False, False)
        
        # Centrar ventana
        edit_window.update_idletasks()
        x = (edit_window.winfo_screenwidth() // 2) - (300)
        y = (edit_window.winfo_screenheight() // 2) - (250)
        edit_window.geometry(f'600x500+{x}+{y}')
        
        # Header
        header = tk.Frame(edit_window, bg="#9b59b6", height=80)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(header, text="✏️ EDITAR PRODUCTO", 
                font=("Segoe UI", 18, "bold"), bg="#9b59b6", fg="white").pack(pady=25)
        
        # Contenido
        content = tk.Frame(edit_window, bg="white", padx=40, pady=30)
        content.pack(fill="both", expand=True)
        
        # ID (solo lectura)
        tk.Label(content, text="ID:", font=("Segoe UI", 10, "bold"), 
                bg="white", fg="#5a6c7d").grid(row=0, column=0, sticky="w", pady=10)
        tk.Label(content, text=str(producto_id), font=("Segoe UI", 11), 
                bg="white", fg="#2c3e50").grid(row=0, column=1, sticky="w", pady=10)
        
        # Nombre
        tk.Label(content, text="Nombre:", font=("Segoe UI", 10, "bold"), 
                bg="white", fg="#5a6c7d").grid(row=1, column=0, sticky="w", pady=10)
        entry_nombre = tk.Entry(content, font=("Segoe UI", 11), width=35,
                               bg="#ecf0f1", relief="flat", bd=2)
        entry_nombre.insert(0, nombre_actual)
        entry_nombre.grid(row=1, column=1, sticky="ew", pady=10, ipady=8)
        
        # Precio Minorista
        tk.Label(content, text="Precio Minorista ($):", font=("Segoe UI", 10, "bold"), 
                bg="white", fg="#5a6c7d").grid(row=2, column=0, sticky="w", pady=10)
        entry_precio_min = tk.Entry(content, font=("Segoe UI", 11), width=35,
                                    bg="#ecf0f1", relief="flat", bd=2)
        entry_precio_min.insert(0, str(precio_min_actual))
        entry_precio_min.grid(row=2, column=1, sticky="ew", pady=10, ipady=8)
        
        # Precio Mayorista
        tk.Label(content, text="Precio Mayorista ($):", font=("Segoe UI", 10, "bold"), 
                bg="white", fg="#5a6c7d").grid(row=3, column=0, sticky="w", pady=10)
        entry_precio_may = tk.Entry(content, font=("Segoe UI", 11), width=35,
                                    bg="#ecf0f1", relief="flat", bd=2)
        entry_precio_may.insert(0, str(precio_may_actual))
        entry_precio_may.grid(row=3, column=1, sticky="ew", pady=10, ipady=8)
        
        # Stock
        tk.Label(content, text="Stock:", font=("Segoe UI", 10, "bold"), 
                bg="white", fg="#5a6c7d").grid(row=4, column=0, sticky="w", pady=10)
        entry_stock = tk.Entry(content, font=("Segoe UI", 11), width=35,
                              bg="#ecf0f1", relief="flat", bd=2)
        entry_stock.insert(0, str(stock_actual))
        entry_stock.grid(row=4, column=1, sticky="ew", pady=10, ipady=8)
        
        content.columnconfigure(1, weight=1)
        
        # Función para guardar cambios
        def guardar_cambios():
            nuevo_nombre = entry_nombre.get().strip()
            
            if not nuevo_nombre:
                messagebox.showerror("Error", "El nombre es obligatorio.")
                return
            
            try:
                nuevo_precio_min = float(entry_precio_min.get().strip())
                nuevo_precio_may = float(entry_precio_may.get().strip())
                nuevo_stock = int(entry_stock.get().strip())
                
                if nuevo_precio_min <= 0 or nuevo_precio_may <= 0:
                    messagebox.showerror("Error", "Los precios deben ser mayores a 0.")
                    return
                
                if nuevo_stock < 0:
                    messagebox.showerror("Error", "El stock no puede ser negativo.")
                    return
                
            except ValueError:
                messagebox.showerror("Error", "Verifique que los valores numéricos sean correctos.")
                return
            
            # Actualizar en la base de datos
            try:
                conn = get_connection()
                c = conn.cursor()
                c.execute('''UPDATE productos 
                            SET nombre = ?, precio_minorista = ?, precio_mayorista = ?, stock = ?
                            WHERE id = ?''',
                         (nuevo_nombre, nuevo_precio_min, nuevo_precio_may, nuevo_stock, producto_id))
                conn.commit()
                conn.close()
                
                messagebox.showinfo("Éxito", "Producto actualizado correctamente.")
                edit_window.destroy()
                self.cargar_productos()
                
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo actualizar el producto:\n{str(e)}")
        
        # Botones
        btn_frame = tk.Frame(content, bg="white")
        btn_frame.grid(row=5, column=0, columnspan=2, pady=30)
        
        btn_guardar = tk.Button(btn_frame, text="✓ Guardar Cambios", command=guardar_cambios,
                               bg="#27ae60", fg="white", font=("Segoe UI", 11, "bold"),
                               cursor="hand2", relief="flat", bd=0, padx=30, pady=12)
        btn_guardar.pack(side="left", padx=10)
        
        btn_cancelar = tk.Button(btn_frame, text="✕ Cancelar", command=edit_window.destroy,
                                bg="#e74c3c", fg="white", font=("Segoe UI", 11, "bold"),
                                cursor="hand2", relief="flat", bd=0, padx=30, pady=12)
        btn_cancelar.pack(side="left", padx=10)
        
        # Efectos hover
        def on_enter_guardar(e):
            btn_guardar['bg'] = '#1e8449'
        def on_leave_guardar(e):
            btn_guardar['bg'] = '#27ae60'
        btn_guardar.bind("<Enter>", on_enter_guardar)
        btn_guardar.bind("<Leave>", on_leave_guardar)
        
        def on_enter_cancelar(e):
            btn_cancelar['bg'] = '#c0392b'
        def on_leave_cancelar(e):
            btn_cancelar['bg'] = '#e74c3c'
        btn_cancelar.bind("<Enter>", on_enter_cancelar)
        btn_cancelar.bind("<Leave>", on_leave_cancelar)
    
    def cerrar_sesion(self):
        """Cierra la sesión actual y vuelve al login"""
        respuesta = messagebox.askyesno("Cerrar Sesión", 
                                       "¿Está seguro que desea cerrar sesión?")
        if respuesta:
            self.root.destroy()

if __name__ == "__main__":
    # Inicializar base de datos ANTES del login
    init_db()
    
    # Bucle principal para permitir múltiples sesiones
    while True:
        # Ventana de login
        login_root = tk.Tk()
        login_app = LoginWindow(login_root)
        login_root.mainloop()
        
        # Verificar si el login fue exitoso
        if login_app.autenticado and login_app.empleado_logueado:
            # Iniciar la aplicación principal
            root = tk.Tk()
            app = LimpiezaApp(root, login_app.empleado_logueado)
            root.mainloop()
            # Después de cerrar sesión, el bucle continúa y vuelve al login
        else:
            # Si no se autenticó (cerró la ventana), salir del programa
            print("Saliendo del sistema.")
            break