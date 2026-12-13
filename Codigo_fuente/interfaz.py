# interfaz.py - Interfaz gráfica de usuario para Cinfila (Cliente y Administrador)
# Responsable: Samuel

import tkinter as tk
from tkinter import ttk, messagebox

from datos import precios_boletas, peliculas, salas, combos, descuento_unal, CONTRASENA_ADMIN
from salas import crear_sala, reservar, convertir_asiento, contar_asientos_libres
from archivos import cargar_todo, guardar_sala, guardar_todo, leer_lineas
from ventas import calcular_cobro, procesar_compra, ARCHIVO_VENTAS


# ===== CONSTANTES VISUALES Y FUNCIONES AUXILIARES =====
BG_FONDO = "#121622"
BG_PANEL = "#1C2233"
BG_SECUNDARIO = "#252D42"
BG_ENTRADA = "#2E3852"

COLOR_ACENTO = "#E50914"
COLOR_EXITO = "#27AE60"
COLOR_INFO = "#2980B9"
COLOR_SELECCION = "#F1C40F"
COLOR_OCUPADO = "#C0392B"
COLOR_NEUTRO = "#4A5568"

TXT_CLARO = "#F5F7FA"
TXT_SUAVE = "#B0B8C9"
TXT_OSCURO = "#121622"

FUENTE_TITULO = ("Segoe UI", 20, "bold")
FUENTE_SUBTITULO = ("Segoe UI", 13, "bold")
FUENTE_TEXTO = ("Segoe UI", 10)
FUENTE_TEXTO_NEGRITA = ("Segoe UI", 10, "bold")
FUENTE_BOTON = ("Segoe UI", 10, "bold")
FUENTE_ASIENTO = ("Consolas", 8, "bold")
FUENTE_RECIBO = ("Consolas", 10)


def formatear_pesos(valor):
    """Formatea un valor numérico entero como moneda con separador de miles."""
    return f"${valor:,}"


def validar_entero_positivo(texto):
    """Devuelve el entero si el texto es un número mayor que 0; si no, devuelve None."""
    limpio = texto.strip()
    if limpio.isdigit() and int(limpio) > 0:
        return int(limpio)
    return None


def reiniciar_sala(salas_estado, id_sala):
    """Deja todos los asientos de una sala libres."""
    if id_sala in salas_estado and id_sala in salas:
        filas = salas[id_sala]["filas"]
        columnas = salas[id_sala]["columnas"]
        salas_estado[id_sala] = crear_sala(filas, columnas)


def ordenar_asientos(lista_asientos):
    """Ordena los códigos de asiento por letra de fila y número de columna."""
    return sorted(lista_asientos, key=lambda codigo: (codigo[0], int(codigo[1:])))


def crear_boton(padre, texto, comando, bg_color, fg_color=TXT_CLARO, fuente=FUENTE_BOTON, ancho=None, estado="normal"):
    """Crea un botón con estilo uniforme para toda la interfaz."""
    opciones = {
        "text": texto,
        "command": comando,
        "bg": bg_color,
        "fg": fg_color,
        "activebackground": bg_color,
        "activeforeground": fg_color,
        "font": fuente,
        "relief": "flat",
        "bd": 0,
        "padx": 14,
        "pady": 8,
        "cursor": "hand2",
        "state": estado,
    }
    if ancho is not None:
        opciones["width"] = ancho
    return tk.Button(padre, **opciones)


def crear_area_desplazable(contenedor, bg_color=BG_FONDO):
    """Crea un marco desplazable vertical y horizontalmente dentro de un contenedor."""
    marco_exterior = tk.Frame(contenedor, bg=bg_color)
    marco_exterior.pack(fill="both", expand=True)

    canvas = tk.Canvas(marco_exterior, bg=bg_color, highlightthickness=0)
    scroll_y = ttk.Scrollbar(marco_exterior, orient="vertical", command=canvas.yview)
    scroll_x = ttk.Scrollbar(marco_exterior, orient="horizontal", command=canvas.xview)
    interior = tk.Frame(canvas, bg=bg_color)

    ventana_id = canvas.create_window((0, 0), window=interior, anchor="nw")
    canvas.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

    scroll_y.pack(side="right", fill="y")
    scroll_x.pack(side="bottom", fill="x")
    canvas.pack(side="left", fill="both", expand=True)

    def ajustar_scroll(event):
        if canvas.winfo_exists():
            canvas.configure(scrollregion=canvas.bbox("all"))

    def ajustar_ancho(event):
        if canvas.winfo_exists():
            ancho = max(event.width, interior.winfo_reqwidth())
            canvas.itemconfig(ventana_id, width=ancho)

    def al_girar_rueda(event):
        if canvas.winfo_exists():
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    interior.bind("<Configure>", ajustar_scroll)
    canvas.bind("<Configure>", ajustar_ancho)
    canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", al_girar_rueda))
    canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))

    return marco_exterior, interior, canvas


# ===== CLASE PRINCIPAL DE LA INTERFAZ =====
class InterfazCinfila:
    """Controla la ventana principal, la navegación y los flujos de cliente y administrador."""

    def __init__(self, root):
        """Inicializa la ventana, carga los datos persistidos y muestra el menú principal."""
        self.root = root
        self.root.title("Cinfila - Autoservicio de Cine")
        self.root.geometry("1100x730")
        self.root.minsize(920, 620)
        self.root.configure(bg=BG_FONDO)

        # Cargar precios, películas, combos, configuración de salas y asientos guardados
        self.salas_estado = cargar_todo()

        # Variables de estado temporal de la compra del cliente
        self.id_pelicula_actual = None
        self.id_sala_actual = None
        self.asientos_seleccionados = []
        self.carrito_combos = {}
        self.es_unal_var = tk.BooleanVar(value=False)

        # Variables de estado temporal del panel administrador
        self.pelicula_editando_id = None
        self.panel_admin = None
        self.botones_menu_admin = {}

        self._configurar_estilos()

        self.contenedor = tk.Frame(self.root, bg=BG_FONDO)
        self.contenedor.pack(fill="both", expand=True)

        self.mostrar_menu_principal()

    def _configurar_estilos(self):
        """Configura los estilos ttk para tablas, listas desplegables y barras de desplazamiento."""
        estilo = ttk.Style()
        estilo.theme_use("clam")

        estilo.configure(
            "Cinfila.Treeview",
            background=BG_PANEL,
            foreground=TXT_CLARO,
            fieldbackground=BG_PANEL,
            rowheight=26,
            font=FUENTE_TEXTO,
        )
        estilo.configure(
            "Cinfila.Treeview.Heading",
            background=BG_SECUNDARIO,
            foreground=TXT_CLARO,
            font=FUENTE_TEXTO_NEGRITA,
            relief="flat",
        )
        estilo.map("Cinfila.Treeview", background=[("selected", COLOR_INFO)], foreground=[("selected", TXT_CLARO)])

        estilo.configure(
            "Cinfila.TCombobox",
            fieldbackground=BG_ENTRADA,
            background=BG_SECUNDARIO,
            foreground=TXT_CLARO,
            arrowcolor=TXT_CLARO,
        )

    def limpiar_contenedor(self):
        """Elimina los widgets de la pantalla actual antes de dibujar la siguiente."""
        # Se desvincula la rueda del ratón para evitar errores sobre lienzos destruidos
        self.root.unbind_all("<MouseWheel>")
        for widget in self.contenedor.winfo_children():
            widget.destroy()

    def crear_encabezado(self, titulo, subtitulo, texto_volver=None, comando_volver=None):
        """Construye la barra superior estándar de cada pantalla."""
        barra = tk.Frame(self.contenedor, bg=BG_PANEL, padx=24, pady=14)
        barra.pack(fill="x")

        bloque_texto = tk.Frame(barra, bg=BG_PANEL)
        bloque_texto.pack(side="left", fill="x", expand=True)

        tk.Label(bloque_texto, text=titulo, bg=BG_PANEL, fg=TXT_CLARO, font=FUENTE_TITULO).pack(anchor="w")
        tk.Label(bloque_texto, text=subtitulo, bg=BG_PANEL, fg=TXT_SUAVE, font=FUENTE_TEXTO).pack(anchor="w")

        if texto_volver and comando_volver:
            crear_boton(barra, texto_volver, comando_volver, BG_SECUNDARIO).pack(side="right", padx=4)

    # ===== MENÚ PRINCIPAL =====
    def mostrar_menu_principal(self):
        """Muestra la pantalla inicial con acceso a Cliente, Administrador y Salir."""
        self.limpiar_contenedor()

        marco_centro = tk.Frame(self.contenedor, bg=BG_FONDO)
        marco_centro.place(relx=0.5, rely=0.5, anchor="center")

        tarjeta = tk.Frame(marco_centro, bg=BG_PANEL, padx=48, pady=40, highlightthickness=1, highlightbackground=BG_SECUNDARIO)
        tarjeta.pack()

        tk.Label(tarjeta, text="CINFILA", bg=BG_PANEL, fg=COLOR_ACENTO, font=("Segoe UI", 30, "bold")).pack()
        tk.Label(
            tarjeta,
            text="Autoservicio de boletas y confitería",
            bg=BG_PANEL,
            fg=TXT_SUAVE,
            font=("Segoe UI", 12),
        ).pack(pady=(4, 24))

        crear_boton(
            tarjeta,
            "1. Modo Cliente (Comprar boletas y combos)",
            self.mostrar_cartelera_cliente,
            COLOR_ACENTO,
            ancho=38,
        ).pack(pady=8)

        crear_boton(
            tarjeta,
            "2. Modo Administrador",
            self.mostrar_login_admin,
            COLOR_INFO,
            ancho=38,
        ).pack(pady=8)

        crear_boton(
            tarjeta,
            "3. Salir",
            self.root.destroy,
            BG_SECUNDARIO,
            ancho=38,
        ).pack(pady=(16, 0))

    # ===== MODO CLIENTE: CARTELERA =====
    def mostrar_cartelera_cliente(self):
        """Muestra la cartelera de películas disponibles para iniciar una compra."""
        self.limpiar_contenedor()

        # Reiniciar los datos temporales de compra antes de elegir una película nueva
        self.id_pelicula_actual = None
        self.id_sala_actual = None
        self.asientos_seleccionados = []
        self.carrito_combos = {}
        self.es_unal_var.set(False)

        self.crear_encabezado(
            "Cartelera Cinfila",
            "Paso 1 de 3: Selecciona la película que deseas ver",
            "Volver al menú principal",
            self.mostrar_menu_principal,
        )

        _, interior, _ = crear_area_desplazable(self.contenedor, BG_FONDO)
        lista = tk.Frame(interior, bg=BG_FONDO, padx=28, pady=20)
        lista.pack(fill="both", expand=True)

        if len(peliculas) == 0:
            tk.Label(lista, text="No hay películas disponibles en cartelera.", bg=BG_FONDO, fg=TXT_SUAVE, font=FUENTE_SUBTITULO).pack(pady=30)
            return

        for id_p, info in peliculas.items():
            formato = info["formato"]
            precio = precios_boletas.get(formato, 0)
            id_sala = info["sala"]

            tarjeta = tk.Frame(lista, bg=BG_PANEL, padx=20, pady=16, highlightthickness=1, highlightbackground=BG_SECUNDARIO)
            tarjeta.pack(fill="x", pady=8)

            info_frame = tk.Frame(tarjeta, bg=BG_PANEL)
            info_frame.pack(side="left", fill="x", expand=True)

            tk.Label(
                info_frame,
                text=f"{id_p}. {info['Titulo']}",
                bg=BG_PANEL,
                fg=TXT_CLARO,
                font=FUENTE_SUBTITULO,
                anchor="w",
            ).pack(anchor="w")

            tk.Label(
                info_frame,
                text=f"Duración: {info['duracion']} min  |  Clasificación: +{info['clasificacion']}  |  Formato: {formato}",
                bg=BG_PANEL,
                fg=TXT_SUAVE,
                font=FUENTE_TEXTO,
            ).pack(anchor="w", pady=(4, 2))

            if id_sala in self.salas_estado and id_sala in salas:
                libres = contar_asientos_libres(self.salas_estado[id_sala])
                tipo_sala = salas[id_sala]["tipo"]
                texto_sala = f"Sala {id_sala} ({tipo_sala})  |  Asientos libres: {libres}  |  Boleta: {formatear_pesos(precio)}"
            else:
                libres = 0
                texto_sala = f"Sala {id_sala} no disponible  |  Boleta: {formatear_pesos(precio)}"

            tk.Label(info_frame, text=texto_sala, bg=BG_PANEL, fg=COLOR_SELECCION, font=FUENTE_TEXTO_NEGRITA).pack(anchor="w")

            accion_frame = tk.Frame(tarjeta, bg=BG_PANEL)
            accion_frame.pack(side="right", padx=(16, 0))

            if id_sala not in self.salas_estado:
                crear_boton(accion_frame, "Sala no disponible", None, COLOR_NEUTRO, estado="disabled").pack()
            elif libres == 0:
                crear_boton(accion_frame, "Sala llena", None, COLOR_OCUPADO, estado="disabled").pack()
            else:
                crear_boton(
                    accion_frame,
                    "Seleccionar asientos",
                    lambda pid=id_p: self.ir_a_asientos(pid),
                    COLOR_ACENTO,
                ).pack()

    def ir_a_asientos(self, id_pelicula):
        """Guarda la película elegida y abre el mapa de asientos de su sala."""
        self.id_pelicula_actual = id_pelicula
        self.id_sala_actual = peliculas[id_pelicula]["sala"]
        self.asientos_seleccionados = []
        self.mostrar_seleccion_asientos()

    # ===== MODO CLIENTE: SELECCIÓN DE ASIENTOS =====
    def mostrar_seleccion_asientos(self):
        """Dibuja la matriz interactiva de asientos libres (L) y ocupados (X) de la sala."""
        self.limpiar_contenedor()

        info_peli = peliculas[self.id_pelicula_actual]
        matriz = self.salas_estado[self.id_sala_actual]
        precio_boleta = precios_boletas.get(info_peli["formato"], 0)
        tipo_sala = salas[self.id_sala_actual]["tipo"]

        self.crear_encabezado(
            f"Sala {self.id_sala_actual} - {tipo_sala}",
            f"Paso 2 de 3: Elige tus asientos para '{info_peli['Titulo']}' ({info_peli['formato']} - {formatear_pesos(precio_boleta)} c/u)",
            "Volver a cartelera",
            self.mostrar_cartelera_cliente,
        )

        # Barra inferior fija con resumen de selección y botones de avance
        barra_inferior = tk.Frame(self.contenedor, bg=BG_PANEL, padx=24, pady=14)
        barra_inferior.pack(side="bottom", fill="x")

        self.lbl_resumen_asientos = tk.Label(barra_inferior, text="", bg=BG_PANEL, fg=TXT_CLARO, font=FUENTE_TEXTO_NEGRITA)
        self.lbl_resumen_asientos.pack(side="left")

        crear_boton(barra_inferior, "Continuar a confitería", self.continuar_a_confiteria, COLOR_EXITO).pack(side="right", padx=(8, 0))
        crear_boton(barra_inferior, "Limpiar selección", self.limpiar_asientos_seleccionados, BG_SECUNDARIO).pack(side="right")

        # Área central desplazable con leyenda, pantalla y matriz de botones
        _, interior, _ = crear_area_desplazable(self.contenedor, BG_FONDO)
        contenido = tk.Frame(interior, bg=BG_FONDO, padx=20, pady=16)
        contenido.pack(anchor="center")

        leyenda = tk.Frame(contenido, bg=BG_FONDO)
        leyenda.pack(pady=(0, 12))
        for color, texto in [(COLOR_EXITO, "Libre (L)"), (COLOR_SELECCION, "Seleccionado"), (COLOR_OCUPADO, "Ocupado (X)")]:
            muestra = tk.Frame(leyenda, bg=color, width=18, height=18)
            muestra.pack(side="left", padx=(12, 6))
            tk.Label(leyenda, text=texto, bg=BG_FONDO, fg=TXT_CLARO, font=FUENTE_TEXTO).pack(side="left")

        pantalla = tk.Label(
            contenido,
            text="P A N T A L L A",
            bg=BG_SECUNDARIO,
            fg=TXT_CLARO,
            font=FUENTE_TEXTO_NEGRITA,
            pady=6,
            width=max(40, len(matriz[0]) * 3),
        )
        pantalla.pack(pady=(0, 14))

        cuadricula = tk.Frame(contenido, bg=BG_FONDO)
        cuadricula.pack()

        # Encabezado numérico de columnas (empieza en 1 igual que salas.py)
        tk.Label(cuadricula, text="", bg=BG_FONDO, width=3).grid(row=0, column=0, padx=2, pady=2)
        for j in range(len(matriz[0])):
            tk.Label(cuadricula, text=str(j + 1), bg=BG_FONDO, fg=TXT_SUAVE, font=FUENTE_ASIENTO, width=3).grid(
                row=0, column=j + 1, padx=2, pady=2
            )

        self.botones_asientos = {}
        for i in range(len(matriz)):
            letra = chr(65 + i)
            tk.Label(cuadricula, text=letra, bg=BG_FONDO, fg=TXT_SUAVE, font=FUENTE_TEXTO_NEGRITA, width=3).grid(
                row=i + 1, column=0, padx=4, pady=2
            )
            for j in range(len(matriz[i])):
                codigo = f"{letra}{j + 1}"
                ocupado = matriz[i][j] == "X"
                if ocupado:
                    btn = tk.Button(
                        cuadricula,
                        text="X",
                        bg=COLOR_OCUPADO,
                        fg=TXT_CLARO,
                        disabledforeground=TXT_CLARO,
                        font=FUENTE_ASIENTO,
                        width=3,
                        relief="flat",
                        state="disabled",
                    )
                else:
                    seleccionado = codigo in self.asientos_seleccionados
                    btn = tk.Button(
                        cuadricula,
                        text=codigo,
                        bg=COLOR_SELECCION if seleccionado else COLOR_EXITO,
                        fg=TXT_OSCURO if seleccionado else TXT_CLARO,
                        activebackground=COLOR_SELECCION,
                        font=FUENTE_ASIENTO,
                        width=3,
                        relief="flat",
                        cursor="hand2",
                        command=lambda c=codigo: self.alternar_asiento(c),
                    )
                btn.grid(row=i + 1, column=j + 1, padx=2, pady=2)
                self.botones_asientos[codigo] = btn

        self._actualizar_texto_asientos()

    def alternar_asiento(self, codigo):
        """Agrega o quita un asiento libre de la selección temporal del cliente."""
        btn = self.botones_asientos[codigo]
        if codigo in self.asientos_seleccionados:
            self.asientos_seleccionados.remove(codigo)
            btn.configure(bg=COLOR_EXITO, fg=TXT_CLARO)
        else:
            self.asientos_seleccionados.append(codigo)
            btn.configure(bg=COLOR_SELECCION, fg=TXT_OSCURO)
        self._actualizar_texto_asientos()

    def limpiar_asientos_seleccionados(self):
        """Deselecciona todos los asientos marcados antes de pasar a confitería."""
        for codigo in list(self.asientos_seleccionados):
            if codigo in self.botones_asientos:
                self.botones_asientos[codigo].configure(bg=COLOR_EXITO, fg=TXT_CLARO)
        self.asientos_seleccionados.clear()
        self._actualizar_texto_asientos()

    def _actualizar_texto_asientos(self):
        """Actualiza la barra inferior con la lista de asientos elegidos y su subtotal."""
        if not self.asientos_seleccionados:
            self.lbl_resumen_asientos.configure(text="Asientos seleccionados: ninguno")
            return

        ordenados = ordenar_asientos(self.asientos_seleccionados)
        formato = peliculas[self.id_pelicula_actual]["formato"]
        subtotal = precios_boletas[formato] * len(ordenados)
        self.lbl_resumen_asientos.configure(
            text=f"Asientos ({len(ordenados)}): {', '.join(ordenados)}  |  Subtotal boletas: {formatear_pesos(subtotal)}"
        )

    def continuar_a_confiteria(self):
        """Valida que haya al menos un asiento seleccionado antes de ir a confitería."""
        if len(self.asientos_seleccionados) == 0:
            messagebox.showwarning("Sin asientos", "Debes seleccionar al menos un asiento para continuar.")
            return
        self.mostrar_confiteria_y_pago()

    # ===== MODO CLIENTE: CONFITERÍA Y DESCUENTO UNAL =====
    def mostrar_confiteria_y_pago(self):
        """Permite agregar combos al carrito, marcar descuento UNAL y confirmar la compra."""
        self.limpiar_contenedor()

        self.crear_encabezado(
            "Confitería y Pago",
            "Paso 3 de 3: Agrega combos de confitería y confirma tu compra",
            "Volver a asientos",
            self.mostrar_seleccion_asientos,
        )

        principal = tk.Frame(self.contenedor, bg=BG_FONDO, padx=24, pady=18)
        principal.pack(fill="both", expand=True)

        # Panel izquierdo con la lista de combos disponibles
        panel_izq = tk.Frame(principal, bg=BG_FONDO)
        panel_izq.pack(side="left", fill="both", expand=True, padx=(0, 16))

        tk.Label(panel_izq, text="Combos de confitería (opcional)", bg=BG_FONDO, fg=TXT_CLARO, font=FUENTE_SUBTITULO).pack(anchor="w", pady=(0, 10))

        _, interior_combos, _ = crear_area_desplazable(panel_izq, BG_FONDO)
        self.labels_cantidad_combo = {}

        for id_c, info in combos.items():
            tarjeta = tk.Frame(interior_combos, bg=BG_PANEL, padx=16, pady=12, highlightthickness=1, highlightbackground=BG_SECUNDARIO)
            tarjeta.pack(fill="x", pady=6)

            datos_c = tk.Frame(tarjeta, bg=BG_PANEL)
            datos_c.pack(side="left", fill="x", expand=True)

            tk.Label(datos_c, text=f"{id_c}. {info['nombre']}", bg=BG_PANEL, fg=TXT_CLARO, font=FUENTE_TEXTO_NEGRITA).pack(anchor="w")
            tk.Label(datos_c, text=info["incluye"], bg=BG_PANEL, fg=TXT_SUAVE, font=FUENTE_TEXTO).pack(anchor="w")
            tk.Label(datos_c, text=formatear_pesos(info["precio"]), bg=BG_PANEL, fg=COLOR_SELECCION, font=FUENTE_TEXTO_NEGRITA).pack(anchor="w", pady=(2, 0))

            controles = tk.Frame(tarjeta, bg=BG_PANEL)
            controles.pack(side="right")

            crear_boton(controles, "-", lambda cid=id_c: self.cambiar_cantidad_combo(cid, -1), BG_SECUNDARIO, ancho=3).pack(side="left")

            cant_actual = self.carrito_combos.get(id_c, 0)
            lbl_cant = tk.Label(controles, text=str(cant_actual), bg=BG_PANEL, fg=TXT_CLARO, font=FUENTE_SUBTITULO, width=3)
            lbl_cant.pack(side="left", padx=6)
            self.labels_cantidad_combo[id_c] = lbl_cant

            crear_boton(controles, "+", lambda cid=id_c: self.cambiar_cantidad_combo(cid, 1), COLOR_INFO, ancho=3).pack(side="left")

        # Panel derecho con el descuento UNAL y la vista previa del cobro
        panel_der = tk.Frame(principal, bg=BG_PANEL, padx=22, pady=20, width=360, highlightthickness=1, highlightbackground=BG_SECUNDARIO)
        panel_der.pack(side="right", fill="y")
        panel_der.pack_propagate(False)

        tk.Label(panel_der, text="Resumen en vivo", bg=BG_PANEL, fg=TXT_CLARO, font=FUENTE_SUBTITULO).pack(anchor="w", pady=(0, 12))

        chk_unal = tk.Checkbutton(
            panel_der,
            text=f"Estudiante UNAL ({round(descuento_unal * 100)}% descuento)",
            variable=self.es_unal_var,
            command=self.actualizar_vista_cobro,
            bg=BG_PANEL,
            fg=TXT_CLARO,
            selectcolor=BG_ENTRADA,
            activebackground=BG_PANEL,
            activeforeground=TXT_CLARO,
            font=FUENTE_TEXTO_NEGRITA,
            cursor="hand2",
        )
        chk_unal.pack(anchor="w", pady=(0, 14))

        self.lbl_cobro_detalle = tk.Label(
            panel_der,
            text="",
            bg=BG_PANEL,
            fg=TXT_SUAVE,
            font=FUENTE_TEXTO,
            justify="left",
            anchor="nw",
            wraplength=310,
        )
        self.lbl_cobro_detalle.pack(fill="both", expand=True, anchor="nw")

        self.lbl_cobro_total = tk.Label(panel_der, text="", bg=BG_PANEL, fg=COLOR_EXITO, font=("Segoe UI", 16, "bold"))
        self.lbl_cobro_total.pack(anchor="w", pady=(10, 14))

        crear_boton(panel_der, "Confirmar compra", self.confirmar_compra, COLOR_EXITO, ancho=28).pack(fill="x")

        self.actualizar_vista_cobro()

    def cambiar_cantidad_combo(self, id_combo, delta):
        """Suma o resta unidades de un combo en el carrito y actualiza el cobro."""
        actual = self.carrito_combos.get(id_combo, 0)
        nuevo = max(0, actual + delta)
        if nuevo == 0:
            self.carrito_combos.pop(id_combo, None)
        else:
            self.carrito_combos[id_combo] = nuevo
        self.labels_cantidad_combo[id_combo].configure(text=str(nuevo))
        self.actualizar_vista_cobro()

    def actualizar_vista_cobro(self):
        """Calcula y muestra en pantalla los subtotales, el descuento UNAL y el total."""
        asientos_ordenados = ordenar_asientos(self.asientos_seleccionados)
        carrito_limpio = {id_c: cant for id_c, cant in self.carrito_combos.items() if cant > 0}
        es_unal = self.es_unal_var.get()

        # calcular_cobro() permite previsualizar el cobro sin generar recibo todavía
        cobro = calcular_cobro(self.id_pelicula_actual, len(asientos_ordenados), carrito_limpio, es_unal)
        peli = peliculas[self.id_pelicula_actual]

        lineas = [
            f"Película: {peli['Titulo']}",
            f"Sala: {self.id_sala_actual} ({peli['formato']})",
            f"Asientos: {', '.join(asientos_ordenados)}",
            "",
            f"Boletas ({len(asientos_ordenados)}): {formatear_pesos(cobro['subtotal_boletas'])}",
            f"Combos: {formatear_pesos(cobro['subtotal_combos'])}",
        ]
        for id_c, cant in carrito_limpio.items():
            lineas.append(f"  - {cant} x {combos[id_c]['nombre']}")

        lineas.append("")
        lineas.append(f"Subtotal: {formatear_pesos(cobro['subtotal'])}")
        if es_unal:
            lineas.append(f"Descuento UNAL ({round(descuento_unal * 100)}%): -{formatear_pesos(cobro['descuento'])}")
        else:
            lineas.append("Descuento UNAL: No aplica")

        self.lbl_cobro_detalle.configure(text="\n".join(lineas))
        self.lbl_cobro_total.configure(text=f"TOTAL: {formatear_pesos(cobro['total'])}")

    # ===== MODO CLIENTE: CONFIRMACIÓN Y RECIBO =====
    def confirmar_compra(self):
        """Reserva los asientos en la sala, ejecuta procesar_compra() y guarda la matriz en archivo."""
        asientos_ordenados = ordenar_asientos(self.asientos_seleccionados)
        matriz_sala = self.salas_estado[self.id_sala_actual]

        # 1. Verificar que todos los asientos sigan libres antes de marcarlos
        posiciones = []
        for codigo in asientos_ordenados:
            pos = convertir_asiento(codigo)
            if pos is None:
                messagebox.showerror("Error", f"El asiento {codigo} no es válido.")
                return
            fila, columna = pos
            if matriz_sala[fila][columna] == "X":
                messagebox.showwarning("Asiento ocupado", f"El asiento {codigo} ya fue ocupado. Por favor elige otro.")
                self.mostrar_seleccion_asientos()
                return
            posiciones.append((fila, columna))

        # 2. Marcar los asientos como ocupados en la matriz de la sala
        for fila, columna in posiciones:
            reservar(matriz_sala, fila, columna)

        carrito_limpio = {id_c: cant for id_c, cant in self.carrito_combos.items() if cant > 0}
        es_unal = self.es_unal_var.get()

        # 3. Llamar a procesar_compra() para calcular, generar el recibo y registrar la venta
        resultado = procesar_compra(self.id_pelicula_actual, asientos_ordenados, carrito_limpio, es_unal)

        # 4. Guardar la matriz de la sala actualizada en su archivo .txt
        guardar_sala(matriz_sala, self.id_sala_actual)

        self.mostrar_resumen_compra(resultado, asientos_ordenados, carrito_limpio, es_unal)

    def mostrar_resumen_compra(self, resultado, asientos, carrito_combos, es_unal):
        """Muestra el resumen final de la compra y el contenido del recibo generado."""
        self.limpiar_contenedor()

        self.crear_encabezado(
            "Compra Exitosa",
            f"Comprobante guardado en {resultado['ruta_recibo']}",
            "Volver al menú principal",
            self.mostrar_menu_principal,
        )

        principal = tk.Frame(self.contenedor, bg=BG_FONDO, padx=28, pady=20)
        principal.pack(fill="both", expand=True)

        peli = peliculas[self.id_pelicula_actual]

        # Tarjeta izquierda con el resumen estructurado de la compra
        tarjeta_resumen = tk.Frame(principal, bg=BG_PANEL, padx=24, pady=20, highlightthickness=1, highlightbackground=BG_SECUNDARIO)
        tarjeta_resumen.pack(side="left", fill="both", expand=True, padx=(0, 16))

        tk.Label(tarjeta_resumen, text="RESUMEN DE TU COMPRA", bg=BG_PANEL, fg=COLOR_EXITO, font=FUENTE_SUBTITULO).pack(anchor="w", pady=(0, 12))

        filas_info = [
            ("Película:", peli["Titulo"]),
            ("Sala:", f"{self.id_sala_actual} ({peli['formato']})"),
            ("Asientos:", ", ".join(asientos)),
            ("Subtotal boletas:", formatear_pesos(resultado["subtotal_boletas"])),
            ("Subtotal combos:", formatear_pesos(resultado["subtotal_combos"])),
            ("Subtotal:", formatear_pesos(resultado["subtotal"])),
            (
                f"Descuento UNAL ({round(descuento_unal * 100)}%):" if es_unal else "Descuento UNAL:",
                f"-{formatear_pesos(resultado['descuento'])}" if es_unal else "No aplicado",
            ),
            ("TOTAL PAGADO:", formatear_pesos(resultado["total"])),
            ("Recibo generado:", resultado["ruta_recibo"]),
        ]

        for etiqueta, valor in filas_info:
            fila = tk.Frame(tarjeta_resumen, bg=BG_PANEL)
            fila.pack(fill="x", pady=3)
            tk.Label(fila, text=etiqueta, bg=BG_PANEL, fg=TXT_SUAVE, font=FUENTE_TEXTO_NEGRITA, width=22, anchor="w").pack(side="left")
            tk.Label(fila, text=valor, bg=BG_PANEL, fg=TXT_CLARO, font=FUENTE_TEXTO, wraplength=320, justify="left", anchor="w").pack(side="left", fill="x", expand=True)

        if carrito_combos:
            tk.Label(tarjeta_resumen, text="Combos llevados:", bg=BG_PANEL, fg=TXT_SUAVE, font=FUENTE_TEXTO_NEGRITA).pack(anchor="w", pady=(10, 2))
            for id_c, cant in carrito_combos.items():
                tk.Label(
                    tarjeta_resumen,
                    text=f"  - {cant} x {combos[id_c]['nombre']} ({formatear_pesos(combos[id_c]['precio'] * cant)})",
                    bg=BG_PANEL,
                    fg=TXT_CLARO,
                    font=FUENTE_TEXTO,
                ).pack(anchor="w")

        botones = tk.Frame(tarjeta_resumen, bg=BG_PANEL)
        botones.pack(fill="x", pady=(20, 0))
        crear_boton(botones, "Realizar otra compra", self.mostrar_cartelera_cliente, COLOR_ACENTO).pack(side="left", padx=(0, 10))
        crear_boton(botones, "Menú principal", self.mostrar_menu_principal, BG_SECUNDARIO).pack(side="left")

        # Tarjeta derecha con el archivo .txt generado
        tarjeta_recibo = tk.Frame(principal, bg=BG_PANEL, padx=20, pady=20, highlightthickness=1, highlightbackground=BG_SECUNDARIO)
        tarjeta_recibo.pack(side="right", fill="both", expand=True)

        tk.Label(tarjeta_recibo, text="Vista previa del recibo (.txt)", bg=BG_PANEL, fg=TXT_CLARO, font=FUENTE_SUBTITULO).pack(anchor="w", pady=(0, 10))

        caja_recibo = tk.Text(tarjeta_recibo, bg=BG_FONDO, fg=TXT_CLARO, font=FUENTE_RECIBO, relief="flat", padx=12, pady=12, wrap="word")
        caja_recibo.pack(fill="both", expand=True)

        try:
            with open(resultado["ruta_recibo"], "r") as archivo:
                contenido_recibo = archivo.read()
        except OSError:
            contenido_recibo = "No se pudo leer el archivo del recibo."

        caja_recibo.insert("1.0", contenido_recibo)
        caja_recibo.configure(state="disabled")

    # ===== MODO ADMINISTRADOR: ACCESO Y MENÚ =====
    def mostrar_login_admin(self):
        """Solicita la contraseña antes de habilitar el menú administrador."""
        self.limpiar_contenedor()

        self.crear_encabezado(
            "Acceso de Administrador",
            "Ingresa la contraseña para gestionar precios, cartelera, salas y ventas",
            "Volver al menú principal",
            self.mostrar_menu_principal,
        )

        marco_centro = tk.Frame(self.contenedor, bg=BG_FONDO)
        marco_centro.place(relx=0.5, rely=0.54, anchor="center")

        tarjeta = tk.Frame(marco_centro, bg=BG_PANEL, padx=36, pady=32, highlightthickness=1, highlightbackground=BG_SECUNDARIO)
        tarjeta.pack()

        tk.Label(tarjeta, text="ACCESO RESTRINGIDO", bg=BG_PANEL, fg=COLOR_INFO, font=FUENTE_SUBTITULO).pack(pady=(0, 16))
        tk.Label(tarjeta, text="Contraseña de administrador:", bg=BG_PANEL, fg=TXT_CLARO, font=FUENTE_TEXTO).pack(anchor="w")

        entrada_clave = tk.Entry(tarjeta, show="*", bg=BG_ENTRADA, fg=TXT_CLARO, insertbackground=TXT_CLARO, font=("Segoe UI", 12), width=28, relief="flat")
        entrada_clave.pack(pady=(6, 18), ipady=6)
        entrada_clave.focus_set()

        def verificar_clave(event=None):
            if entrada_clave.get() == CONTRASENA_ADMIN:
                self.mostrar_menu_admin()
            else:
                messagebox.showerror("Acceso denegado", "Contraseña incorrecta.")
                entrada_clave.delete(0, "end")

        entrada_clave.bind("<Return>", verificar_clave)
        crear_boton(tarjeta, "Ingresar", verificar_clave, COLOR_INFO, ancho=24).pack()

    def mostrar_menu_admin(self):
        """Construye la vista del panel administrador con barra lateral y área de trabajo."""
        self.limpiar_contenedor()

        self.crear_encabezado(
            "Panel de Administrador",
            "Gestión del cine con guardado automático en archivos .txt",
            "Salir al menú principal",
            self.mostrar_menu_principal,
        )

        cuerpo = tk.Frame(self.contenedor, bg=BG_FONDO)
        cuerpo.pack(fill="both", expand=True)

        barra_lat = tk.Frame(cuerpo, bg=BG_PANEL, width=240, padx=14, pady=18)
        barra_lat.pack(side="left", fill="y")
        barra_lat.pack_propagate(False)

        self.panel_admin = tk.Frame(cuerpo, bg=BG_FONDO)
        self.panel_admin.pack(side="right", fill="both", expand=True)

        opciones = [
            ("estado", "1. Ver estado del cine", self.mostrar_estado_admin),
            ("precios", "2. Modificar precios", self.mostrar_precios_admin),
            ("peliculas", "3. Gestionar películas", self.mostrar_peliculas_admin),
            ("salas", "4. Gestionar salas", self.mostrar_salas_admin),
            ("reporte", "5. Ver reporte de ventas", self.mostrar_reporte_admin),
        ]

        self.botones_menu_admin = {}
        for clave, texto, accion in opciones:
            btn = crear_boton(barra_lat, texto, accion, BG_SECUNDARIO, ancho=24)
            btn.configure(anchor="w")
            btn.pack(fill="x", pady=5)
            self.botones_menu_admin[clave] = btn

        self.mostrar_estado_admin()

    def _preparar_panel_admin(self, seccion_activa):
        """Limpia el panel derecho del administrador y resalta la opción activa."""
        self.root.unbind_all("<MouseWheel>")
        for widget in self.panel_admin.winfo_children():
            widget.destroy()

        for clave, btn in self.botones_menu_admin.items():
            btn.configure(bg=COLOR_INFO if clave == seccion_activa else BG_SECUNDARIO)

    # ===== MODO ADMINISTRADOR: ESTADO ACTUAL DEL CINE =====
    def mostrar_estado_admin(self):
        """Muestra precios vigentes, películas en cartelera, salas y combos."""
        self._preparar_panel_admin("estado")
        _, interior, _ = crear_area_desplazable(self.panel_admin, BG_FONDO)
        cont = tk.Frame(interior, bg=BG_FONDO, padx=24, pady=20)
        cont.pack(fill="both", expand=True)

        tk.Label(cont, text="Estado Actual del Cine", bg=BG_FONDO, fg=TXT_CLARO, font=FUENTE_TITULO).pack(anchor="w", pady=(0, 14))

        # Precios de boletas
        card_precios = tk.Frame(cont, bg=BG_PANEL, padx=18, pady=14)
        card_precios.pack(fill="x", pady=6)
        tk.Label(card_precios, text="[Precios de boletas]", bg=BG_PANEL, fg=COLOR_SELECCION, font=FUENTE_SUBTITULO).pack(anchor="w", pady=(0, 6))
        for formato, precio in precios_boletas.items():
            tk.Label(card_precios, text=f"  • Formato {formato}: {formatear_pesos(precio)}", bg=BG_PANEL, fg=TXT_CLARO, font=FUENTE_TEXTO).pack(anchor="w")

        # Películas en cartelera
        card_pelis = tk.Frame(cont, bg=BG_PANEL, padx=18, pady=14)
        card_pelis.pack(fill="x", pady=6)
        tk.Label(card_pelis, text="[Películas en cartelera]", bg=BG_PANEL, fg=COLOR_SELECCION, font=FUENTE_SUBTITULO).pack(anchor="w", pady=(0, 6))
        for id_p, info in peliculas.items():
            tk.Label(
                card_pelis,
                text=f"  {id_p}. {info['Titulo']} | {info['duracion']} min | +{info['clasificacion']} | {info['formato']} | Sala {info['sala']}",
                bg=BG_PANEL,
                fg=TXT_CLARO,
                font=FUENTE_TEXTO,
            ).pack(anchor="w")

        # Salas
        card_salas = tk.Frame(cont, bg=BG_PANEL, padx=18, pady=14)
        card_salas.pack(fill="x", pady=6)
        tk.Label(card_salas, text="[Salas]", bg=BG_PANEL, fg=COLOR_SELECCION, font=FUENTE_SUBTITULO).pack(anchor="w", pady=(0, 6))
        for id_s, info in salas.items():
            libres = contar_asientos_libres(self.salas_estado[id_s]) if id_s in self.salas_estado else 0
            total_sillas = info["filas"] * info["columnas"]
            tk.Label(
                card_salas,
                text=f"  • Sala {id_s}: {info['tipo']} ({info['filas']} filas x {info['columnas']} columnas) — {libres}/{total_sillas} libres",
                bg=BG_PANEL,
                fg=TXT_CLARO,
                font=FUENTE_TEXTO,
            ).pack(anchor="w")

        # Combos de confitería
        card_combos = tk.Frame(cont, bg=BG_PANEL, padx=18, pady=14)
        card_combos.pack(fill="x", pady=6)
        tk.Label(card_combos, text="[Combos de confitería]", bg=BG_PANEL, fg=COLOR_SELECCION, font=FUENTE_SUBTITULO).pack(anchor="w", pady=(0, 6))
        for id_c, info in combos.items():
            tk.Label(
                card_combos,
                text=f"  {id_c}. {info['nombre']} ({info['incluye']}) -> {formatear_pesos(info['precio'])}",
                bg=BG_PANEL,
                fg=TXT_CLARO,
                font=FUENTE_TEXTO,
            ).pack(anchor="w")

    # ===== MODO ADMINISTRADOR: MODIFICAR PRECIOS =====
    def mostrar_precios_admin(self):
        """Permite editar precios de boletas (2D, 3D, 4D) y precios de combos."""
        self._preparar_panel_admin("precios")
        _, interior, _ = crear_area_desplazable(self.panel_admin, BG_FONDO)
        cont = tk.Frame(interior, bg=BG_FONDO, padx=24, pady=20)
        cont.pack(fill="both", expand=True)

        tk.Label(cont, text="Modificar Precios", bg=BG_FONDO, fg=TXT_CLARO, font=FUENTE_TITULO).pack(anchor="w", pady=(0, 14))

        # Bloque 1: Precios de boletas
        card_boletas = tk.Frame(cont, bg=BG_PANEL, padx=20, pady=16)
        card_boletas.pack(fill="x", pady=8)
        tk.Label(card_boletas, text="1. Precio de boletas (2D, 3D, 4D)", bg=BG_PANEL, fg=COLOR_SELECCION, font=FUENTE_SUBTITULO).pack(anchor="w", pady=(0, 10))

        formatos = list(precios_boletas.keys())
        formato_var = tk.StringVar(value=formatos[0] if formatos else "")
        lbl_actual_boleta = tk.Label(card_boletas, text="", bg=BG_PANEL, fg=TXT_SUAVE, font=FUENTE_TEXTO)

        def refrescar_boleta(event=None):
            fmt = formato_var.get()
            if fmt in precios_boletas:
                lbl_actual_boleta.configure(text=f"Precio actual de {fmt}: {formatear_pesos(precios_boletas[fmt])}")

        fila_b = tk.Frame(card_boletas, bg=BG_PANEL)
        fila_b.pack(fill="x", pady=4)
        tk.Label(fila_b, text="Formato:", bg=BG_PANEL, fg=TXT_CLARO, font=FUENTE_TEXTO, width=14, anchor="w").pack(side="left")
        combo_formato = ttk.Combobox(fila_b, textvariable=formato_var, values=formatos, state="readonly", width=18, style="Cinfila.TCombobox")
        combo_formato.pack(side="left", padx=(0, 14))
        combo_formato.bind("<<ComboboxSelected>>", refrescar_boleta)
        lbl_actual_boleta.pack(anchor="w", pady=(4, 6))
        refrescar_boleta()

        fila_nb = tk.Frame(card_boletas, bg=BG_PANEL)
        fila_nb.pack(fill="x", pady=4)
        tk.Label(fila_nb, text="Nuevo precio:", bg=BG_PANEL, fg=TXT_CLARO, font=FUENTE_TEXTO, width=14, anchor="w").pack(side="left")
        entry_precio_boleta = tk.Entry(fila_nb, bg=BG_ENTRADA, fg=TXT_CLARO, insertbackground=TXT_CLARO, font=FUENTE_TEXTO, width=20, relief="flat")
        entry_precio_boleta.pack(side="left", ipady=4, padx=(0, 12))

        def guardar_precio_boleta():
            fmt = formato_var.get()
            nuevo = validar_entero_positivo(entry_precio_boleta.get())
            if nuevo is None:
                messagebox.showerror("Valor inválido", "Por favor escribe un número mayor a 0.")
                return
            precios_boletas[fmt] = nuevo
            guardar_todo(self.salas_estado)
            entry_precio_boleta.delete(0, "end")
            refrescar_boleta()
            messagebox.showinfo("Guardado", f"Nuevo precio de {fmt}: {formatear_pesos(nuevo)}")

        crear_boton(fila_nb, "Guardar precio de boleta", guardar_precio_boleta, COLOR_EXITO).pack(side="left")

        # Bloque 2: Precios de combos
        card_combos = tk.Frame(cont, bg=BG_PANEL, padx=20, pady=16)
        card_combos.pack(fill="x", pady=12)
        tk.Label(card_combos, text="2. Precio de combos de confitería", bg=BG_PANEL, fg=COLOR_SELECCION, font=FUENTE_SUBTITULO).pack(anchor="w", pady=(0, 10))

        ids_combos = list(combos.keys())
        opciones_combos = [f"{id_c} - {combos[id_c]['nombre']}" for id_c in ids_combos]
        combo_var = tk.StringVar(value=opciones_combos[0] if opciones_combos else "")
        lbl_actual_combo = tk.Label(card_combos, text="", bg=BG_PANEL, fg=TXT_SUAVE, font=FUENTE_TEXTO)

        def obtener_id_combo():
            texto = combo_var.get()
            if " - " in texto:
                return int(texto.split(" - ")[0])
            return None

        def refrescar_combo(event=None):
            cid = obtener_id_combo()
            if cid in combos:
                lbl_actual_combo.configure(text=f"Precio actual de '{combos[cid]['nombre']}': {formatear_pesos(combos[cid]['precio'])}")

        fila_c = tk.Frame(card_combos, bg=BG_PANEL)
        fila_c.pack(fill="x", pady=4)
        tk.Label(fila_c, text="Combo:", bg=BG_PANEL, fg=TXT_CLARO, font=FUENTE_TEXTO, width=14, anchor="w").pack(side="left")
        combo_lista = ttk.Combobox(fila_c, textvariable=combo_var, values=opciones_combos, state="readonly", width=34, style="Cinfila.TCombobox")
        combo_lista.pack(side="left", padx=(0, 14))
        combo_lista.bind("<<ComboboxSelected>>", refrescar_combo)
        lbl_actual_combo.pack(anchor="w", pady=(4, 6))
        refrescar_combo()

        fila_nc = tk.Frame(card_combos, bg=BG_PANEL)
        fila_nc.pack(fill="x", pady=4)
        tk.Label(fila_nc, text="Nuevo precio:", bg=BG_PANEL, fg=TXT_CLARO, font=FUENTE_TEXTO, width=14, anchor="w").pack(side="left")
        entry_precio_combo = tk.Entry(fila_nc, bg=BG_ENTRADA, fg=TXT_CLARO, insertbackground=TXT_CLARO, font=FUENTE_TEXTO, width=20, relief="flat")
        entry_precio_combo.pack(side="left", ipady=4, padx=(0, 12))

        def guardar_precio_combo():
            cid = obtener_id_combo()
            nuevo = validar_entero_positivo(entry_precio_combo.get())
            if cid is None or nuevo is None:
                messagebox.showerror("Valor inválido", "Por favor escribe un número mayor a 0.")
                return
            combos[cid]["precio"] = nuevo
            guardar_todo(self.salas_estado)
            entry_precio_combo.delete(0, "end")
            refrescar_combo()
            messagebox.showinfo("Guardado", "Precio del combo actualizado.")

        crear_boton(fila_nc, "Guardar precio de combo", guardar_precio_combo, COLOR_EXITO).pack(side="left")

    # ===== MODO ADMINISTRADOR: GESTIÓN DE PELÍCULAS =====
    def mostrar_peliculas_admin(self):
        """Permite cambiar datos de una película, agregar una nueva o eliminar una existente."""
        self._preparar_panel_admin("peliculas")
        self.pelicula_editando_id = None

        _, interior, _ = crear_area_desplazable(self.panel_admin, BG_FONDO)
        cont = tk.Frame(interior, bg=BG_FONDO, padx=24, pady=20)
        cont.pack(fill="both", expand=True)

        tk.Label(cont, text="Gestión de Películas", bg=BG_FONDO, fg=TXT_CLARO, font=FUENTE_TITULO).pack(anchor="w", pady=(0, 12))

        # Tabla con las películas en cartelera
        tabla_frame = tk.Frame(cont, bg=BG_PANEL, padx=12, pady=12)
        tabla_frame.pack(fill="x", pady=(0, 14))

        columnas = ("id", "titulo", "duracion", "clasificacion", "formato", "sala")
        tabla = ttk.Treeview(tabla_frame, columns=columnas, show="headings", height=6, style="Cinfila.Treeview")
        for col, cabecera, ancho in [
            ("id", "ID", 50),
            ("titulo", "Título", 320),
            ("duracion", "Duración (min)", 110),
            ("clasificacion", "Clasif.", 70),
            ("formato", "Formato", 80),
            ("sala", "Sala", 60),
        ]:
            tabla.heading(col, text=cabecera)
            tabla.column(col, width=ancho, anchor="w" if col == "titulo" else "center")
        tabla.pack(fill="x")

        # Formulario compartido para editar o agregar una película
        form = tk.Frame(cont, bg=BG_PANEL, padx=20, pady=16)
        form.pack(fill="x")

        lbl_modo = tk.Label(form, text="Selecciona una película arriba para editar/eliminar o llena los datos para agregar una nueva", bg=BG_PANEL, fg=COLOR_SELECCION, font=FUENTE_TEXTO_NEGRITA)
        lbl_modo.pack(anchor="w", pady=(0, 10))

        campos = {}
        grid_form = tk.Frame(form, bg=BG_PANEL)
        grid_form.pack(fill="x")

        for idx, (clave, etiqueta) in enumerate([
            ("titulo", "Título:"),
            ("duracion", "Duración (min):"),
            ("clasificacion", "Clasificación (+edad):"),
        ]):
            tk.Label(grid_form, text=etiqueta, bg=BG_PANEL, fg=TXT_CLARO, font=FUENTE_TEXTO, width=20, anchor="w").grid(row=idx, column=0, pady=4, sticky="w")
            entrada = tk.Entry(grid_form, bg=BG_ENTRADA, fg=TXT_CLARO, insertbackground=TXT_CLARO, font=FUENTE_TEXTO, width=44, relief="flat")
            entrada.grid(row=idx, column=1, pady=4, ipady=4, sticky="w")
            campos[clave] = entrada

        formato_var = tk.StringVar(value=list(precios_boletas.keys())[0])
        sala_var = tk.StringVar(value=str(list(salas.keys())[0]))

        tk.Label(grid_form, text="Formato:", bg=BG_PANEL, fg=TXT_CLARO, font=FUENTE_TEXTO, width=20, anchor="w").grid(row=3, column=0, pady=4, sticky="w")
        ttk.Combobox(grid_form, textvariable=formato_var, values=list(precios_boletas.keys()), state="readonly", width=18, style="Cinfila.TCombobox").grid(row=3, column=1, pady=4, sticky="w")

        tk.Label(grid_form, text="Sala asignada:", bg=BG_PANEL, fg=TXT_CLARO, font=FUENTE_TEXTO, width=20, anchor="w").grid(row=4, column=0, pady=4, sticky="w")
        ttk.Combobox(grid_form, textvariable=sala_var, values=[str(k) for k in salas.keys()], state="readonly", width=18, style="Cinfila.TCombobox").grid(row=4, column=1, pady=4, sticky="w")

        def cargar_tabla():
            for item in tabla.get_children():
                tabla.delete(item)
            for id_p, info in peliculas.items():
                tabla.insert("", "end", iid=str(id_p), values=(id_p, info["Titulo"], info["duracion"], f"+{info['clasificacion']}", info["formato"], info["sala"]))

        def al_seleccionar_fila(event):
            seleccion = tabla.selection()
            if not seleccion:
                return
            id_p = int(seleccion[0])
            info = peliculas[id_p]
            self.pelicula_editando_id = id_p
            lbl_modo.configure(text=f"Editando película #{id_p}: {info['Titulo']}")

            campos["titulo"].delete(0, "end")
            campos["titulo"].insert(0, info["Titulo"])
            campos["duracion"].delete(0, "end")
            campos["duracion"].insert(0, str(info["duracion"]))
            campos["clasificacion"].delete(0, "end")
            campos["clasificacion"].insert(0, str(info["clasificacion"]))
            formato_var.set(info["formato"])
            sala_var.set(str(info["sala"]))

        tabla.bind("<<TreeviewSelect>>", al_seleccionar_fila)

        def limpiar_formulario():
            self.pelicula_editando_id = None
            tabla.selection_remove(tabla.selection())
            lbl_modo.configure(text="Modo creación: completa los datos para agregar una película nueva")
            for entrada in campos.values():
                entrada.delete(0, "end")

        def leer_datos_formulario():
            # Se reemplaza ";" por "," porque ";" separa los campos en peliculas.txt
            titulo = campos["titulo"].get().strip().replace(";", ",")
            if titulo == "":
                messagebox.showerror("Error", "El título no puede estar vacío.")
                return None
            duracion = validar_entero_positivo(campos["duracion"].get())
            if duracion is None:
                messagebox.showerror("Error", "La duración debe ser un número mayor a 0.")
                return None
            clasif = validar_entero_positivo(campos["clasificacion"].get())
            if clasif is None:
                messagebox.showerror("Error", "La clasificación debe ser un número mayor a 0 (ej. 7, 12, 15, 18).")
                return None
            formato = formato_var.get().strip().upper()
            if formato not in precios_boletas:
                messagebox.showerror("Error", "Formato no válido.")
                return None
            sala = int(sala_var.get())
            return {
                "Titulo": titulo,
                "duracion": duracion,
                "clasificacion": clasif,
                "formato": formato,
                "sala": sala,
            }

        def guardar_edicion():
            if self.pelicula_editando_id is None or self.pelicula_editando_id not in peliculas:
                messagebox.showwarning("Sin selección", "Selecciona primero una película de la tabla para editar.")
                return
            nuevos_datos = leer_datos_formulario()
            if nuevos_datos is None:
                return
            id_p = self.pelicula_editando_id
            sala_anterior = peliculas[id_p]["sala"]
            peliculas[id_p] = nuevos_datos

            # Se reinician las salas para no dejar sillas ocupadas de otra función
            reiniciar_sala(self.salas_estado, sala_anterior)
            reiniciar_sala(self.salas_estado, nuevos_datos["sala"])
            guardar_todo(self.salas_estado)
            cargar_tabla()
            tabla.selection_set(str(id_p))
            messagebox.showinfo("Actualizada", f"Película #{id_p} actualizada correctamente.")

        def agregar_pelicula():
            nuevos_datos = leer_datos_formulario()
            if nuevos_datos is None:
                return
            nuevo_id = max(list(peliculas.keys())) + 1 if len(peliculas) > 0 else 1
            peliculas[nuevo_id] = nuevos_datos
            reiniciar_sala(self.salas_estado, nuevos_datos["sala"])
            guardar_todo(self.salas_estado)
            cargar_tabla()
            limpiar_formulario()
            messagebox.showinfo("Agregada", f"Película '{nuevos_datos['Titulo']}' agregada con ID #{nuevo_id}.")

        def eliminar_pelicula_seleccionada():
            if len(peliculas) <= 1:
                messagebox.showwarning("No permitido", "No se puede eliminar: debe quedar al menos una película en cartelera.")
                return
            if self.pelicula_editando_id is None or self.pelicula_editando_id not in peliculas:
                messagebox.showwarning("Sin selección", "Selecciona una película de la tabla para eliminar.")
                return

            id_p = self.pelicula_editando_id
            titulo = peliculas[id_p]["Titulo"]
            sala_liberada = peliculas[id_p]["sala"]

            if not messagebox.askyesno("Confirmar eliminación", f"¿Seguro que deseas eliminar '{titulo}'?"):
                return

            del peliculas[id_p]

            # Solo se reinician los asientos si ninguna otra película usa esa sala
            sala_en_uso = any(info["sala"] == sala_liberada for info in peliculas.values())
            if not sala_en_uso:
                reiniciar_sala(self.salas_estado, sala_liberada)

            guardar_todo(self.salas_estado)
            cargar_tabla()
            limpiar_formulario()
            messagebox.showinfo("Eliminada", f"Película '{titulo}' eliminada. La sala {sala_liberada} quedó actualizada.")

        fila_btns = tk.Frame(form, bg=BG_PANEL)
        fila_btns.pack(fill="x", pady=(14, 0))
        crear_boton(fila_btns, "Guardar cambios", guardar_edicion, COLOR_INFO).pack(side="left", padx=(0, 8))
        crear_boton(fila_btns, "Agregar como nueva", agregar_pelicula, COLOR_EXITO).pack(side="left", padx=(0, 8))
        crear_boton(fila_btns, "Eliminar seleccionada", eliminar_pelicula_seleccionada, COLOR_ACENTO).pack(side="left", padx=(0, 8))
        crear_boton(fila_btns, "Limpiar campos", limpiar_formulario, BG_SECUNDARIO).pack(side="left")

        cargar_tabla()

    # ===== MODO ADMINISTRADOR: GESTIÓN DE SALAS =====
    def mostrar_salas_admin(self):
        """Permite reasignar la sala de una película, cambiar el tipo de sala y reiniciar asientos."""
        self._preparar_panel_admin("salas")
        _, interior, _ = crear_area_desplazable(self.panel_admin, BG_FONDO)
        cont = tk.Frame(interior, bg=BG_FONDO, padx=24, pady=20)
        cont.pack(fill="both", expand=True)

        tk.Label(cont, text="Gestión de Salas", bg=BG_FONDO, fg=TXT_CLARO, font=FUENTE_TITULO).pack(anchor="w", pady=(0, 12))

        # Resumen actual de las salas
        card_resumen = tk.Frame(cont, bg=BG_PANEL, padx=16, pady=12)
        card_resumen.pack(fill="x", pady=(0, 12))
        lbl_estado_salas = tk.Label(card_resumen, text="", bg=BG_PANEL, fg=TXT_CLARO, font=FUENTE_TEXTO, justify="left", anchor="w")
        lbl_estado_salas.pack(anchor="w")

        def refrescar_resumen_salas():
            lineas = []
            for id_s, info in salas.items():
                libres = contar_asientos_libres(self.salas_estado[id_s]) if id_s in self.salas_estado else 0
                total_sillas = info["filas"] * info["columnas"]
                pelis_sala = [p["Titulo"] for p in peliculas.values() if p["sala"] == id_s]
                texto_pelis = ", ".join(pelis_sala) if pelis_sala else "Sin película asignada"
                lineas.append(f"Sala {id_s}: {info['tipo']} ({info['filas']}x{info['columnas']}) | Libres: {libres}/{total_sillas} | Películas: {texto_pelis}")
            lbl_estado_salas.configure(text="\n".join(lineas))

        refrescar_resumen_salas()

        # 1. Reasignar sala de una película
        card_reasignar = tk.Frame(cont, bg=BG_PANEL, padx=18, pady=14)
        card_reasignar.pack(fill="x", pady=6)
        tk.Label(card_reasignar, text="1. Reasignar la sala de una película", bg=BG_PANEL, fg=COLOR_SELECCION, font=FUENTE_SUBTITULO).pack(anchor="w", pady=(0, 8))

        opciones_pelis = [f"{id_p} - {info['Titulo']} (Sala {info['sala']})" for id_p, info in peliculas.items()]
        peli_var = tk.StringVar(value=opciones_pelis[0] if opciones_pelis else "")
        nueva_sala_var = tk.StringVar(value=str(list(salas.keys())[0]))

        fila_r = tk.Frame(card_reasignar, bg=BG_PANEL)
        fila_r.pack(fill="x")
        combo_pelis = ttk.Combobox(fila_r, textvariable=peli_var, values=opciones_pelis, state="readonly", width=42, style="Cinfila.TCombobox")
        combo_pelis.pack(side="left", padx=(0, 10))
        tk.Label(fila_r, text="Nueva sala:", bg=BG_PANEL, fg=TXT_CLARO, font=FUENTE_TEXTO).pack(side="left", padx=(0, 6))
        ttk.Combobox(fila_r, textvariable=nueva_sala_var, values=[str(k) for k in salas.keys()], state="readonly", width=8, style="Cinfila.TCombobox").pack(side="left", padx=(0, 12))

        def reasignar_sala():
            if " - " not in peli_var.get():
                return
            id_p = int(peli_var.get().split(" - ")[0])
            sala_anterior = peliculas[id_p]["sala"]
            nueva_sala = int(nueva_sala_var.get())
            peliculas[id_p]["sala"] = nueva_sala
            reiniciar_sala(self.salas_estado, sala_anterior)
            reiniciar_sala(self.salas_estado, nueva_sala)
            guardar_todo(self.salas_estado)
            nuevas_opciones = [f"{pid} - {info['Titulo']} (Sala {info['sala']})" for pid, info in peliculas.items()]
            combo_pelis.configure(values=nuevas_opciones)
            peli_var.set(f"{id_p} - {peliculas[id_p]['Titulo']} (Sala {nueva_sala})")
            refrescar_resumen_salas()
            messagebox.showinfo("Sala reasignada", f"Ahora '{peliculas[id_p]['Titulo']}' se proyecta en la sala {nueva_sala}.")

        crear_boton(fila_r, "Reasignar sala", reasignar_sala, COLOR_INFO).pack(side="left")

        # 2. Cambiar el tipo de una sala
        card_tipo = tk.Frame(cont, bg=BG_PANEL, padx=18, pady=14)
        card_tipo.pack(fill="x", pady=6)
        tk.Label(card_tipo, text="2. Cambiar el tipo de una sala", bg=BG_PANEL, fg=COLOR_SELECCION, font=FUENTE_SUBTITULO).pack(anchor="w", pady=(0, 8))

        sala_tipo_var = tk.StringVar(value=str(list(salas.keys())[0]))
        fila_t = tk.Frame(card_tipo, bg=BG_PANEL)
        fila_t.pack(fill="x")
        tk.Label(fila_t, text="Sala:", bg=BG_PANEL, fg=TXT_CLARO, font=FUENTE_TEXTO).pack(side="left", padx=(0, 6))
        combo_sala_tipo = ttk.Combobox(fila_t, textvariable=sala_tipo_var, values=[str(k) for k in salas.keys()], state="readonly", width=8, style="Cinfila.TCombobox")
        combo_sala_tipo.pack(side="left", padx=(0, 12))
        tk.Label(fila_t, text="Nuevo tipo:", bg=BG_PANEL, fg=TXT_CLARO, font=FUENTE_TEXTO).pack(side="left", padx=(0, 6))
        entry_tipo = tk.Entry(fila_t, bg=BG_ENTRADA, fg=TXT_CLARO, insertbackground=TXT_CLARO, font=FUENTE_TEXTO, width=26, relief="flat")
        entry_tipo.pack(side="left", ipady=4, padx=(0, 12))

        def cargar_tipo_actual(event=None):
            id_s = int(sala_tipo_var.get())
            entry_tipo.delete(0, "end")
            entry_tipo.insert(0, salas[id_s]["tipo"])

        combo_sala_tipo.bind("<<ComboboxSelected>>", cargar_tipo_actual)
        cargar_tipo_actual()

        def guardar_tipo_sala():
            id_s = int(sala_tipo_var.get())
            nuevo_tipo = entry_tipo.get().strip().replace(";", ",")
            if nuevo_tipo == "":
                messagebox.showerror("Error", "El tipo de sala no puede estar vacío.")
                return
            salas[id_s]["tipo"] = nuevo_tipo
            guardar_todo(self.salas_estado)
            refrescar_resumen_salas()
            messagebox.showinfo("Actualizada", f"Sala {id_s} actualizada a '{nuevo_tipo}'.")

        crear_boton(fila_t, "Cambiar tipo", guardar_tipo_sala, COLOR_EXITO).pack(side="left")

        # 3. Reiniciar los asientos de una sala
        card_reiniciar = tk.Frame(cont, bg=BG_PANEL, padx=18, pady=14)
        card_reiniciar.pack(fill="x", pady=6)
        tk.Label(card_reiniciar, text="3. Reiniciar los asientos de una sala", bg=BG_PANEL, fg=COLOR_SELECCION, font=FUENTE_SUBTITULO).pack(anchor="w", pady=(0, 8))

        sala_reiniciar_var = tk.StringVar(value=str(list(salas.keys())[0]))
        fila_re = tk.Frame(card_reiniciar, bg=BG_PANEL)
        fila_re.pack(fill="x")
        tk.Label(fila_re, text="Sala a reiniciar:", bg=BG_PANEL, fg=TXT_CLARO, font=FUENTE_TEXTO).pack(side="left", padx=(0, 6))
        ttk.Combobox(fila_re, textvariable=sala_reiniciar_var, values=[str(k) for k in salas.keys()], state="readonly", width=8, style="Cinfila.TCombobox").pack(side="left", padx=(0, 12))

        def reiniciar_asientos_sala():
            id_s = int(sala_reiniciar_var.get())
            if not messagebox.askyesno("Confirmar reinicio", f"¿Seguro que deseas dejar todos los asientos libres en la sala {id_s}?"):
                return
            reiniciar_sala(self.salas_estado, id_s)
            guardar_todo(self.salas_estado)
            refrescar_resumen_salas()
            messagebox.showinfo("Sala reiniciada", f"Asientos de la sala {id_s} reiniciados.")

        crear_boton(fila_re, "Reiniciar asientos", reiniciar_asientos_sala, COLOR_ACENTO).pack(side="left")

    # ===== MODO ADMINISTRADOR: REPORTE DE VENTAS =====
    def mostrar_reporte_admin(self):
        """Lee ventas.csv y muestra totales recaudados, boletas por película y detalle de ventas."""
        self._preparar_panel_admin("reporte")
        _, interior, _ = crear_area_desplazable(self.panel_admin, BG_FONDO)
        cont = tk.Frame(interior, bg=BG_FONDO, padx=24, pady=20)
        cont.pack(fill="both", expand=True)

        cabecera = tk.Frame(cont, bg=BG_FONDO)
        cabecera.pack(fill="x", pady=(0, 12))
        tk.Label(cabecera, text="Reporte de Ventas", bg=BG_FONDO, fg=TXT_CLARO, font=FUENTE_TITULO).pack(side="left")
        crear_boton(cabecera, "Actualizar", self.mostrar_reporte_admin, BG_SECUNDARIO).pack(side="right")

        lineas = leer_lineas(ARCHIVO_VENTAS)
        if len(lineas) == 0:
            tk.Label(cont, text="Aún no hay ventas registradas.", bg=BG_FONDO, fg=TXT_SUAVE, font=FUENTE_SUBTITULO).pack(anchor="w", pady=20)
            return

        total_recaudado = 0
        boletas_por_pelicula = {}
        registros = []

        for linea in lineas:
            partes = linea.split(";")
            if len(partes) < 8:
                continue
            numero = partes[0]
            id_p = int(partes[1])
            boletas = int(partes[2])
            texto_combos = partes[3] if partes[3] != "" else "Sin combos"
            es_unal = "Sí" if partes[4] == "1" else "No"
            subtotal = int(partes[5])
            descuento = int(partes[6])
            total = int(partes[7])

            total_recaudado += total
            boletas_por_pelicula[id_p] = boletas_por_pelicula.get(id_p, 0) + boletas
            nombre_peli = peliculas[id_p]["Titulo"] if id_p in peliculas else f"Película #{id_p}"
            registros.append((numero, nombre_peli, boletas, texto_combos, es_unal, formatear_pesos(subtotal), formatear_pesos(descuento), formatear_pesos(total)))

        # Tarjetas de resumen general
        fila_kpi = tk.Frame(cont, bg=BG_FONDO)
        fila_kpi.pack(fill="x", pady=(0, 12))

        for titulo_kpi, valor_kpi, color_kpi in [
            ("Ventas realizadas", str(len(registros)), COLOR_INFO),
            ("Total recaudado", formatear_pesos(total_recaudado), COLOR_EXITO),
        ]:
            card_kpi = tk.Frame(fila_kpi, bg=BG_PANEL, padx=22, pady=14)
            card_kpi.pack(side="left", padx=(0, 14))
            tk.Label(card_kpi, text=titulo_kpi, bg=BG_PANEL, fg=TXT_SUAVE, font=FUENTE_TEXTO).pack(anchor="w")
            tk.Label(card_kpi, text=valor_kpi, bg=BG_PANEL, fg=color_kpi, font=("Segoe UI", 18, "bold")).pack(anchor="w")

        # Boletas vendidas por película
        card_pelis = tk.Frame(cont, bg=BG_PANEL, padx=18, pady=14)
        card_pelis.pack(fill="x", pady=(0, 12))
        tk.Label(card_pelis, text="Boletas por película", bg=BG_PANEL, fg=COLOR_SELECCION, font=FUENTE_SUBTITULO).pack(anchor="w", pady=(0, 6))
        for id_p, cantidad in boletas_por_pelicula.items():
            nombre = peliculas[id_p]["Titulo"] if id_p in peliculas else f"Película #{id_p}"
            tk.Label(card_pelis, text=f"  • {nombre}: {cantidad} boletas", bg=BG_PANEL, fg=TXT_CLARO, font=FUENTE_TEXTO).pack(anchor="w")

        # Tabla con todas las ventas registradas en ventas.csv
        card_tabla = tk.Frame(cont, bg=BG_PANEL, padx=14, pady=14)
        card_tabla.pack(fill="both", expand=True)
        tk.Label(card_tabla, text="Historial detallado (ventas.csv)", bg=BG_PANEL, fg=TXT_CLARO, font=FUENTE_SUBTITULO).pack(anchor="w", pady=(0, 8))

        cols = ("recibo", "pelicula", "boletas", "combos", "unal", "subtotal", "descuento", "total")
        tabla = ttk.Treeview(card_tabla, columns=cols, show="headings", height=8, style="Cinfila.Treeview")
        for col, cabecera_col, ancho in [
            ("recibo", "N°", 50),
            ("pelicula", "Película", 240),
            ("boletas", "Boletas", 70),
            ("combos", "Combos (id:cant)", 120),
            ("unal", "UNAL", 60),
            ("subtotal", "Subtotal", 95),
            ("descuento", "Descuento", 95),
            ("total", "Total", 95),
        ]:
            tabla.heading(col, text=cabecera_col)
            tabla.column(col, width=ancho, anchor="w" if col == "pelicula" else "center")

        for fila in registros:
            tabla.insert("", "end", values=fila)
        tabla.pack(fill="both", expand=True)


# ===== INICIO DEL PROGRAMA =====
def main():
    """Inicia la ventana principal de la interfaz gráfica."""
    root = tk.Tk()
    InterfazCinfila(root)
    root.mainloop()


if __name__ == "__main__":
    main()
