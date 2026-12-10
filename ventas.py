# ===== IMPORTACIONES Y CONSTANTES ======
import os
from datetime import datetime

from datos import precios_boletas, peliculas, combos, descuento_unal

CARPETA_RECIBOS = "recibos"
ARCHIVO_VENTAS = "ventas.csv"


# ===== CALCULOS DEL COBRO =====

# Subtotal de boletas segun el formato de la pelicula
def calcular_subtotal_boletas(id_pelicula, cantidad):
    formato = peliculas[id_pelicula]["formato"]
    return precios_boletas[formato] * cantidad


# Subtotal de combos: recibe un diccionario {id_combo: cantidad}
def calcular_subtotal_combos(carrito_combos):
    subtotal = 0
    for id_combo, cantidad in carrito_combos.items():
        subtotal += combos[id_combo]["precio"] * cantidad
    return subtotal


# Descuento de estudiante UNAL
def calcular_descuento(subtotal, es_unal):
    if es_unal:
        return round(subtotal * descuento_unal)
    return 0


# Cobro completo (boletas + combos - descuento)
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

# Crear el recibo en la carpeta recibos/
def generar_recibo(id_pelicula, asientos, carrito_combos, es_unal, cobro):
    os.makedirs(CARPETA_RECIBOS, exist_ok=True)
    ahora = datetime.now()
    ruta = os.path.join(CARPETA_RECIBOS, f"recibo_{ahora:%Y%m%d_%H%M%S}.txt")

    peli = peliculas[id_pelicula]
    precio_boleta = precios_boletas[peli["formato"]]

    lineas = []

    # Encabezado
    lineas.append("=" * 44)
    lineas.append("              CINFILA - COMPROBANTE")
    lineas.append("=" * 44)
    lineas.append(f"Fecha: {ahora:%Y-%m-%d %H:%M:%S}")
    lineas.append("")

    # Datos de la pelicula y asientos
    lineas.append(f"Pelicula: {peli['Titulo']}")
    lineas.append(f"Formato: {peli['formato']}")
    lineas.append(f"Sala: {peli['sala']}")
    lineas.append(f"Asientos: {', '.join(asientos)}")
    lineas.append("")

    # Boletas
    lineas.append(f"Boletas: {len(asientos)} x ${precio_boleta:,} = ${cobro['subtotal_boletas']:,}")

    # Combos
    if carrito_combos:
        lineas.append("")
        lineas.append("Confiteria:")
        for id_combo, cantidad in carrito_combos.items():
            c = combos[id_combo]
            lineas.append(f"  {cantidad} x {c['nombre']} (${c['precio']:,}) = ${c['precio'] * cantidad:,}")
    else:
        lineas.append("Confiteria: sin combos")

    # Totales y descuento
    lineas.append("")
    lineas.append("-" * 44)
    lineas.append(f"Subtotal:            ${cobro['subtotal']:,}")
    if es_unal:
        lineas.append(f"Descuento UNAL ({int(descuento_unal * 100)}%): -${cobro['descuento']:,}")
    else:
        lineas.append("Descuento UNAL:      no aplica")
    lineas.append(f"TOTAL A PAGAR:       ${cobro['total']:,}")
    lineas.append("=" * 44)
    lineas.append("   Gracias por tu compra. Disfruta la funcion!")

    # Escribir el archivo
    with open(ruta, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas) + "\n")
    return ruta


# Agregar la venta a ventas.csv (para los reportes del administrador)
def registrar_venta(id_pelicula, asientos, carrito_combos, es_unal, cobro):
    existe = os.path.exists(ARCHIVO_VENTAS)
    texto_combos = ";".join(f"{i}:{c}" for i, c in carrito_combos.items())
    with open(ARCHIVO_VENTAS, "a", encoding="utf-8") as f:
        if not existe:
            f.write("fecha,id_pelicula,boletas,combos,es_unal,subtotal,descuento,total\n")
        f.write(
            f"{datetime.now():%Y-%m-%d %H:%M:%S},{id_pelicula},{len(asientos)},"
            f"{texto_combos},{int(es_unal)},{cobro['subtotal']},"
            f"{cobro['descuento']},{cobro['total']}\n"
        )


# ===== PUENTE CON LA INTERFAZ GRAFICA (SAMUEL) =====

# Funcion que se llama al confirmar la compra: calcula, guarda recibo y venta
def procesar_compra(id_pelicula, asientos, carrito_combos, es_unal):
    cobro = calcular_cobro(id_pelicula, len(asientos), carrito_combos, es_unal)
    cobro["ruta_recibo"] = generar_recibo(id_pelicula, asientos, carrito_combos, es_unal, cobro)
    registrar_venta(id_pelicula, asientos, carrito_combos, es_unal, cobro)
    return cobro


# ===== VALIDACIONES RECURSIVAS (CONSOLA) =====

# Pide una opcion que este dentro de las validas
def pedir_opcion_valida(mensaje, opciones_validas):
    entrada = input(mensaje).strip()
    if entrada.isdigit() and int(entrada) in opciones_validas:
        return int(entrada)
    print("Opción inválida. Intenta de nuevo.")
    return pedir_opcion_valida(mensaje, opciones_validas)


# Pregunta de si/no
def pedir_si_no(mensaje):
    entrada = input(mensaje + " (s/n): ").strip().lower()
    if entrada in ("s", "si", "sí"):
        return True
    if entrada in ("n", "no"):
        return False
    print("Responde 's' o 'n'.")
    return pedir_si_no(mensaje)


# Cantidad de un combo (entero mayor a 0)
def pedir_cantidad_combo():
    entrada = input("¿Cuántos deseas?: ").strip()
    if entrada.isdigit() and int(entrada) > 0:
        return int(entrada)
    print("Escribe un número mayor a 0.")
    return pedir_cantidad_combo()


# ===== CONFITERIA Y FLUJO DE COMPRA (CONSOLA) =====

# Arma el carrito de combos (se repite mientras el usuario quiera mas)
def pedir_combos(carrito=None):
    if carrito is None:
        carrito = {}

    if not pedir_si_no("¿Deseas agregar un combo de confitería?"):
        return carrito

    print()
    print("--- COMBOS ---")
    for id_c, info in combos.items():
        print(f"{id_c}. {info['nombre']} ({info['incluye']}) -> ${info['precio']:,}")

    id_combo = pedir_opcion_valida("Número de combo: ", list(combos.keys()))
    cantidad = pedir_cantidad_combo()
    carrito[id_combo] = carrito.get(id_combo, 0) + cantidad
    print(f"Agregado: {cantidad} x {combos[id_combo]['nombre']}")
    return pedir_combos(carrito)


# Un ciclo de compra completo por consola
def flujo_consola(salas_estado):
    from salas import disponibilidad_sala

    # Cartelera
    print()
    print("--- CARTELERA ---")
    print()
    for id_p, p in peliculas.items():
        print(f"{id_p}. {p['Titulo']}")
        print(f"   Formato: {p['formato']}")
        print(f"   Sala: {p['sala']}")
        print(f"   Precio: ${precios_boletas[p['formato']]:,}")
        print()

    # Eleccion de pelicula y asientos
    id_pelicula = pedir_opcion_valida("Elige la película: ", list(peliculas.keys()))
    sala = salas_estado[peliculas[id_pelicula]["sala"]]

    asientos = disponibilidad_sala(sala)
    if not asientos:
        print("No se compraron boletas.")
        return None

    # Combos y descuento
    carrito = pedir_combos()
    es_unal = pedir_si_no("¿Eres estudiante de la Universidad Nacional de Colombia?")

    # Cobro y recibo
    resultado = procesar_compra(id_pelicula, asientos, carrito, es_unal)

    # Resumen en pantalla
    print()
    print("--- RESUMEN ---")
    print(f"Boletas: ${resultado['subtotal_boletas']:,}")
    print(f"Combos:  ${resultado['subtotal_combos']:,}")
    if es_unal:
        print(f"Descuento UNAL: -${resultado['descuento']:,}")
    print(f"TOTAL:   ${resultado['total']:,}")
    print(f"Recibo guardado en: {resultado['ruta_recibo']}")
    return resultado
