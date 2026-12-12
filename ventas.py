# ventas.py
# Aquí está todo lo que tiene que ver con la plata: cuánto cuesta la compra,
# el descuento para estudiantes de la UNAL, el recibo en .txt y el registro de ventas.
# También está el paso a paso que ve el cliente por consola cuando compra.
# Responsable: Mateo

# Traemos lo que necesitamos de los otros archivos para no volver a escribirlo
from datos import precios_boletas, peliculas, combos, descuento_unal
from salas import disponibilidad_sala, pedir_opcion_valida, pedir_si_no, pedir_entero_positivo
from archivos import guardar_sala, asegurar_archivo, leer_lineas

# Nombres de los archivos donde guardamos cosas. Los dejamos arriba como
# constantes para que, si hay que cambiar un nombre, se cambie en un solo lugar.
ARCHIVO_VENTAS = "ventas.csv"
ARCHIVO_CONTADOR = "contador.txt"


# ===== NÚMERO DE RECIBO =====
# Cada recibo necesita un número distinto (recibo_1, recibo_2...). Para que no se
# repita aunque cierren el programa, el último número se guarda en un archivo.
def leer_contador():
    """Dice cuál es el número del próximo recibo. Si no hay nada guardado, empieza en 1."""
    lineas = leer_lineas(ARCHIVO_CONTADOR)
    # Solo usamos lo que dice el archivo si de verdad hay un número escrito
    if len(lineas) > 0 and lineas[0].isdigit():
        return int(lineas[0])
    return 1


def guardar_contador(numero):
    # Modo "w": se borra lo anterior y queda escrito solo el número nuevo
    archivo = open(ARCHIVO_CONTADOR, "w")
    archivo.write(str(numero))
    archivo.close()


# ===== CÁLCULOS DEL COBRO =====
# Cuánto cuestan las boletas: el precio depende del formato de la película (2D, 3D o 4D)
def calcular_subtotal_boletas(id_pelicula, cantidad):
    formato = peliculas[id_pelicula]["formato"]
    return precios_boletas[formato] * cantidad


# Cuánto cuestan los combos. El carrito es un diccionario {id_combo: cantidad},
# por ejemplo {1: 2} significa "2 combos del número 1".
def calcular_subtotal_combos(carrito_combos):
    subtotal = 0
    for id_combo, cantidad in carrito_combos.items():
        subtotal = subtotal + combos[id_combo]["precio"] * cantidad
    return subtotal


# Descuento solo si es estudiante UNAL. Usamos round() para que quede un número
# entero y no salgan centavos raros.
def calcular_descuento(subtotal, es_unal):
    if es_unal:
        return round(subtotal * descuento_unal)
    return 0


# Junta todo lo anterior: boletas + combos - descuento.
# Devuelve un diccionario con todos los valores para poder mostrarlos después.
def calcular_cobro(id_pelicula, cantidad_boletas, carrito_combos, es_unal):
    sub_boletas = calcular_subtotal_boletas(id_pelicula, cantidad_boletas)
    sub_combos = calcular_subtotal_combos(carrito_combos)
    subtotal = sub_boletas + sub_combos
    descuento = calcular_descuento(subtotal, es_unal)
    return {
        "subtotal_boletas": sub_boletas,
        "subtotal_combos": sub_combos,
        "subtotal": subtotal,
        "descuento": descuento,
        "total": subtotal - descuento,
    }


# ===== RECIBO .txt Y REGISTRO DE VENTAS =====
def generar_recibo(numero, id_pelicula, asientos, carrito_combos, es_unal, cobro):
    """Escribe el recibo en un archivo recibo_N.txt y devuelve el nombre del archivo."""
    ruta = "recibo_" + str(numero) + ".txt"
    peli = peliculas[id_pelicula]
    precio_boleta = precios_boletas[peli["formato"]]

    # Los asientos vienen en una lista; aquí los pegamos en un solo texto (ej. "A1 A2 ")
    texto_asientos = ""
    for a in asientos:
        texto_asientos = texto_asientos + a + " "

    # Ahora sí, línea por línea, escribimos el recibo
    archivo = open(ruta, "w")
    archivo.write("=" * 44 + "\n")  # "=" * 44 repite el símbolo 44 veces, es solo para decorar
    archivo.write("   CINFILA - COMPROBANTE No. " + str(numero) + "\n")
    archivo.write("=" * 44 + "\n")
    archivo.write("Película: " + peli["Titulo"] + "\n")
    archivo.write("Formato: " + peli["formato"] + "\n")
    archivo.write("Sala: " + str(peli["sala"]) + "\n")
    archivo.write("Asientos: " + texto_asientos + "\n")
    archivo.write("\n")
    archivo.write("Boletas: " + str(len(asientos)) + " x $" + str(precio_boleta)
                  + " = $" + str(cobro["subtotal_boletas"]) + "\n")

    # La confitería solo se detalla si el cliente pidió algo
    if len(carrito_combos) > 0:
        archivo.write("Confitería:\n")
        for id_combo, cantidad in carrito_combos.items():
            c = combos[id_combo]
            archivo.write("  " + str(cantidad) + " x " + c["nombre"] + " ($" + str(c["precio"])
                          + ") = $" + str(c["precio"] * cantidad) + "\n")
    else:
        archivo.write("Confitería: sin combos\n")

    archivo.write("-" * 44 + "\n")
    archivo.write("Subtotal: $" + str(cobro["subtotal"]) + "\n")
    # Mostramos el descuento solo si aplicó (el porcentaje sale de datos.py, no está escrito a mano)
    if es_unal:
        porcentaje = round(descuento_unal * 100)
        archivo.write("Descuento UNAL (" + str(porcentaje) + "%): -$" + str(cobro["descuento"]) + "\n")
    else:
        archivo.write("Descuento UNAL: no aplica\n")
    archivo.write("TOTAL A PAGAR: $" + str(cobro["total"]) + "\n")
    archivo.write("=" * 44 + "\n")
    archivo.write("  ¡Gracias por tu compra! Disfruta la función\n")
    archivo.close()
    return ruta


def registrar_venta(numero, id_pelicula, asientos, carrito_combos, es_unal, cobro):
    """Guarda una línea con los datos de la venta al final de ventas.csv, para el reporte."""
    # Los combos los guardamos como texto, por ejemplo "1:2,3:1" (combo 1 x2 y combo 3 x1)
    texto_combos = ""
    for id_combo, cantidad in carrito_combos.items():
        if texto_combos != "":
            texto_combos = texto_combos + ","
        texto_combos = texto_combos + str(id_combo) + ":" + str(cantidad)

    # En el archivo guardamos 1 si era estudiante UNAL y 0 si no
    unal = 0
    if es_unal:
        unal = 1

    # Modo "a" (append): agrega al final sin borrar las ventas anteriores.
    # Los datos se separan con ";" para poder separarlos después con split(";")
    archivo = open(ARCHIVO_VENTAS, "a")
    archivo.write(str(numero) + ";" + str(id_pelicula) + ";" + str(len(asientos)) + ";"
                  + texto_combos + ";" + str(unal) + ";" + str(cobro["subtotal"]) + ";"
                  + str(cobro["descuento"]) + ";" + str(cobro["total"]) + "\n")
    archivo.close()


# ===== PUENTE CON LA INTERFAZ GRÁFICA (SAMUEL) =====
# Esta es la función que Samuel llama cuando el cliente confirma la compra.
# Hace todo en orden: calcula el cobro, crea el recibo, registra la venta
# y deja listo el número para el siguiente recibo.
def procesar_compra(id_pelicula, asientos, carrito_combos, es_unal):
    numero = leer_contador()
    cobro = calcular_cobro(id_pelicula, len(asientos), carrito_combos, es_unal)
    cobro["ruta_recibo"] = generar_recibo(numero, id_pelicula, asientos, carrito_combos, es_unal, cobro)
    registrar_venta(numero, id_pelicula, asientos, carrito_combos, es_unal, cobro)
    guardar_contador(numero + 1)
    return cobro


# ===== REPORTE PARA EL ADMINISTRADOR =====
def reporte_ventas():
    """Lee ventas.csv y muestra cuántas ventas hubo, cuánta plata entró y las boletas de cada película."""
    lineas = leer_lineas(ARCHIVO_VENTAS)
    # Si el archivo está vacío todavía no se ha vendido nada
    if len(lineas) == 0:
        print("\nAún no hay ventas registradas.")
        return

    total_recaudado = 0
    boletas_por_pelicula = {}  # va a quedar algo como {1: 4, 3: 2} = película 1 con 4 boletas, película 3 con 2

    # Cada línea es una venta. split(";") la parte en pedazos y
    # usamos la posición de cada pedazo: [1] = película, [2] = boletas, [7] = total pagado
    for linea in lineas:
        partes = linea.split(";")
        id_p = int(partes[1])
        boletas = int(partes[2])
        total_recaudado = total_recaudado + int(partes[7])
        # Si la película ya está en el diccionario le sumamos; si no, la agregamos
        if id_p in boletas_por_pelicula:
            boletas_por_pelicula[id_p] = boletas_por_pelicula[id_p] + boletas
        else:
            boletas_por_pelicula[id_p] = boletas

    print("\n--- REPORTE DE VENTAS ---")
    print("Ventas realizadas: " + str(len(lineas)))
    print("Total recaudado: $" + str(total_recaudado))
    print("Boletas por película:")
    for id_p, boletas in boletas_por_pelicula.items():
        # Por si el administrador borró o cambió esa película después de la venta
        if id_p in peliculas:
            nombre = peliculas[id_p]["Titulo"]
        else:
            nombre = "Película #" + str(id_p)
        print("  " + nombre + ": " + str(boletas))


# ===== CONFITERÍA Y FLUJO DE COMPRA (CONSOLA) =====
def pedir_combos():
    """Arma el carrito de combos {id_combo: cantidad}. Sigue preguntando mientras el cliente quiera más."""
    carrito = {}
    quiere_mas = pedir_si_no("¿Deseas agregar un combo de confitería?")
    while quiere_mas:
        print("\n--- COMBOS ---")
        for id_c, info in combos.items():
            print(str(id_c) + ". " + info["nombre"] + " (" + info["incluye"] + ") -> $" + str(info["precio"]))
        id_combo = pedir_opcion_valida("Número de combo: ", list(combos.keys()))
        cantidad = pedir_entero_positivo("¿Cuántos deseas?: ")
        # Si ya había pedido ese combo, solo le sumamos la cantidad nueva
        if id_combo in carrito:
            carrito[id_combo] = carrito[id_combo] + cantidad
        else:
            carrito[id_combo] = cantidad
        print("Agregado: " + str(cantidad) + " x " + combos[id_combo]["nombre"])
        quiere_mas = pedir_si_no("¿Deseas agregar otro combo?")
    return carrito


def flujo_consola(salas_estado):
    """Una compra completa por consola: película, asientos, combos, descuento y recibo."""
    # 1. Mostramos la cartelera con formato, sala y precio de cada película
    print("\n--- CARTELERA ---\n")
    for id_p, p in peliculas.items():
        print(str(id_p) + ". " + p["Titulo"])
        print("   Formato: " + p["formato"] + " | Sala: " + str(p["sala"])
              + " | Precio: $" + str(precios_boletas[p["formato"]]))
        print()

    # 2. El cliente elige película y escogemos la sala que le corresponde
    id_pelicula = pedir_opcion_valida("Elige la película: ", list(peliculas.keys()))
    id_sala = peliculas[id_pelicula]["sala"]
    sala = salas_estado[id_sala]

    # 3. Elige sus asientos. Si la sala está llena la lista vuelve vacía y no seguimos
    asientos = disponibilidad_sala(sala)
    if len(asientos) == 0:
        print("No se compraron boletas.")
        return None

    # 4. Confitería y pregunta del descuento
    carrito = pedir_combos()
    es_unal = pedir_si_no("¿Eres estudiante de la Universidad Nacional de Colombia?")

    # 5. Cobramos, hacemos el recibo y guardamos los asientos que quedaron ocupados
    resultado = procesar_compra(id_pelicula, asientos, carrito, es_unal)
    guardar_sala(sala, id_sala)

    # 6. Resumen en pantalla para el cliente
    print("\n--- RESUMEN ---")
    print("Boletas: $" + str(resultado["subtotal_boletas"]))
    print("Combos: $" + str(resultado["subtotal_combos"]))
    if es_unal:
        print("Descuento UNAL: -$" + str(resultado["descuento"]))
    print("TOTAL: $" + str(resultado["total"]))
    print("Recibo guardado en: " + resultado["ruta_recibo"])
    return resultado
    
