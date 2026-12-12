# ventas.py - Cobro, descuento UNAL, recibo .txt, registro de ventas y flujo por consola
# Responsable: Mateo

from datos import precios_boletas, peliculas, combos, descuento_unal
from salas import disponibilidad_sala, pedir_opcion_valida, pedir_si_no, pedir_entero_positivo
from archivos import guardar_sala, asegurar_archivo, leer_lineas

ARCHIVO_VENTAS = "ventas.csv"
ARCHIVO_CONTADOR = "contador.txt"


# ===== NÚMERO DE RECIBO (se guarda en un archivo para no repetirlo) =====
def leer_contador():
    """Lee el número del próximo recibo. Si el archivo está vacío, empieza en 1."""
    lineas = leer_lineas(ARCHIVO_CONTADOR)
    if len(lineas) > 0 and lineas[0].isdigit():
        return int(lineas[0])
    return 1


def guardar_contador(numero):
    archivo = open(ARCHIVO_CONTADOR, "w")
    archivo.write(str(numero))
    archivo.close()


# ===== CÁLCULOS DEL COBRO =====
# Subtotal de boletas según el formato de la película
def calcular_subtotal_boletas(id_pelicula, cantidad):
    formato = peliculas[id_pelicula]["formato"]
    return precios_boletas[formato] * cantidad


# Subtotal de combos: recibe un diccionario {id_combo: cantidad}
def calcular_subtotal_combos(carrito_combos):
    subtotal = 0
    for id_combo, cantidad in carrito_combos.items():
        subtotal = subtotal + combos[id_combo]["precio"] * cantidad
    return subtotal


# Descuento de estudiante UNAL
def calcular_descuento(subtotal, es_unal):
    if es_unal:
        return round(subtotal * descuento_unal)
    return 0


# Cobro completo (boletas + combos - descuento). Devuelve un diccionario.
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
    """Crea el archivo recibo_N.txt con el detalle de la compra y devuelve su nombre."""
    ruta = "recibo_" + str(numero) + ".txt"
    peli = peliculas[id_pelicula]
    precio_boleta = precios_boletas[peli["formato"]]

    texto_asientos = ""
    for a in asientos:
        texto_asientos = texto_asientos + a + " "

    archivo = open(ruta, "w")
    archivo.write("=" * 44 + "\n")
    archivo.write("   CINFILA - COMPROBANTE No. " + str(numero) + "\n")
    archivo.write("=" * 44 + "\n")
    archivo.write("Película: " + peli["Titulo"] + "\n")
    archivo.write("Formato: " + peli["formato"] + "\n")
    archivo.write("Sala: " + str(peli["sala"]) + "\n")
    archivo.write("Asientos: " + texto_asientos + "\n")
    archivo.write("\n")
    archivo.write("Boletas: " + str(len(asientos)) + " x $" + str(precio_boleta)
                  + " = $" + str(cobro["subtotal_boletas"]) + "\n")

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
    """Agrega una línea al final de ventas.csv (modo "a" = añadir sin borrar lo anterior)."""
    texto_combos = ""
    for id_combo, cantidad in carrito_combos.items():
        if texto_combos != "":
            texto_combos = texto_combos + ","
        texto_combos = texto_combos + str(id_combo) + ":" + str(cantidad)

    unal = 0
    if es_unal:
        unal = 1

    archivo = open(ARCHIVO_VENTAS, "a")
    archivo.write(str(numero) + ";" + str(id_pelicula) + ";" + str(len(asientos)) + ";"
                  + texto_combos + ";" + str(unal) + ";" + str(cobro["subtotal"]) + ";"
                  + str(cobro["descuento"]) + ";" + str(cobro["total"]) + "\n")
    archivo.close()


# ===== PUENTE CON LA INTERFAZ GRÁFICA (SAMUEL) =====
# Se llama al confirmar la compra: calcula, guarda el recibo y registra la venta.
def procesar_compra(id_pelicula, asientos, carrito_combos, es_unal):
    numero = leer_contador()
    cobro = calcular_cobro(id_pelicula, len(asientos), carrito_combos, es_unal)
    cobro["ruta_recibo"] = generar_recibo(numero, id_pelicula, asientos, carrito_combos, es_unal, cobro)
    registrar_venta(numero, id_pelicula, asientos, carrito_combos, es_unal, cobro)
    guardar_contador(numero + 1)
    return cobro


# ===== REPORTE PARA EL ADMINISTRADOR =====
def reporte_ventas():
    """Lee ventas.csv y muestra cuántas ventas hubo, boletas por película y el total recaudado."""
    lineas = leer_lineas(ARCHIVO_VENTAS)
    if len(lineas) == 0:
        print("\nAún no hay ventas registradas.")
        return

    total_recaudado = 0
    boletas_por_pelicula = {}  # {id_pelicula: boletas vendidas}
    for linea in lineas:
        partes = linea.split(";")
        id_p = int(partes[1])
        boletas = int(partes[2])
        total_recaudado = total_recaudado + int(partes[7])
        if id_p in boletas_por_pelicula:
            boletas_por_pelicula[id_p] = boletas_por_pelicula[id_p] + boletas
        else:
            boletas_por_pelicula[id_p] = boletas

    print("\n--- REPORTE DE VENTAS ---")
    print("Ventas realizadas: " + str(len(lineas)))
    print("Total recaudado: $" + str(total_recaudado))
    print("Boletas por película:")
    for id_p, boletas in boletas_por_pelicula.items():
        if id_p in peliculas:
            nombre = peliculas[id_p]["Titulo"]
        else:
            nombre = "Película #" + str(id_p)
        print("  " + nombre + ": " + str(boletas))


# ===== CONFITERÍA Y FLUJO DE COMPRA (CONSOLA) =====
def pedir_combos():
    """Arma el carrito de combos {id_combo: cantidad}. Se repite mientras quiera más."""
    carrito = {}
    quiere_mas = pedir_si_no("¿Deseas agregar un combo de confitería?")
    while quiere_mas:
        print("\n--- COMBOS ---")
        for id_c, info in combos.items():
            print(str(id_c) + ". " + info["nombre"] + " (" + info["incluye"] + ") -> $" + str(info["precio"]))
        id_combo = pedir_opcion_valida("Número de combo: ", list(combos.keys()))
        cantidad = pedir_entero_positivo("¿Cuántos deseas?: ")
        if id_combo in carrito:
            carrito[id_combo] = carrito[id_combo] + cantidad
        else:
            carrito[id_combo] = cantidad
        print("Agregado: " + str(cantidad) + " x " + combos[id_combo]["nombre"])
        quiere_mas = pedir_si_no("¿Deseas agregar otro combo?")
    return carrito


def flujo_consola(salas_estado):
    """Un ciclo de compra completo por consola."""
    print("\n--- CARTELERA ---\n")
    for id_p, p in peliculas.items():
        print(str(id_p) + ". " + p["Titulo"])
        print("   Formato: " + p["formato"] + " | Sala: " + str(p["sala"])
              + " | Precio: $" + str(precios_boletas[p["formato"]]))
        print()

    id_pelicula = pedir_opcion_valida("Elige la película: ", list(peliculas.keys()))
    id_sala = peliculas[id_pelicula]["sala"]
    sala = salas_estado[id_sala]
    asientos = disponibilidad_sala(sala)
    if len(asientos) == 0:
        print("No se compraron boletas.")
        return None

    carrito = pedir_combos()
    es_unal = pedir_si_no("¿Eres estudiante de la Universidad Nacional de Colombia?")

    # Cobro, recibo y guardado de los asientos ocupados
    resultado = procesar_compra(id_pelicula, asientos, carrito, es_unal)
    guardar_sala(sala, id_sala)

    print("\n--- RESUMEN ---")
    print("Boletas: $" + str(resultado["subtotal_boletas"]))
    print("Combos: $" + str(resultado["subtotal_combos"]))
    if es_unal:
        print("Descuento UNAL: -$" + str(resultado["descuento"]))
    print("TOTAL: $" + str(resultado["total"]))
    print("Recibo guardado en: " + resultado["ruta_recibo"])
    return resultado
