# salas.py - Matrices de las salas, reservas de asientos y validaciones recursivas
# Responsable: Viviana

from datos import salas

LETRAS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"  # la fila 0 es la A, la 1 es la B, etc.


# ===== CREAR LAS SALAS (MATRICES) =====
def crear_sala(filas, columnas):
    """Crea una matriz de filas x columnas con todos los asientos libres ("L")."""
    sala = []
    for i in range(filas):
        fila = []
        for j in range(columnas):
            fila.append("L")
        sala.append(fila)
    return sala


def crear_todas_las_salas():
    """Crea la matriz de cada sala usando las filas y columnas de datos.py."""
    salas_estado = {}
    for numero, datos_sala in salas.items():
        salas_estado[numero] = crear_sala(datos_sala["filas"], datos_sala["columnas"])
    return salas_estado


# ===== MOSTRAR LA SALA =====
def mostrar_sala(sala):
    """Imprime la sala. L = libre, X = ocupado."""
    encabezado = "   "
    for numero in range(1, len(sala[0]) + 1):
        if numero < 10:
            encabezado = encabezado + str(numero) + "  "
        else:
            encabezado = encabezado + str(numero) + " "
    print(encabezado)

    for i in range(len(sala)):
        linea = LETRAS[i] + "  "
        for asiento in sala[i]:
            linea = linea + asiento + "  "
        print(linea)


# ===== RESERVAS =====
def reservar(sala, fila, columna):
    """Marca el asiento como ocupado. Devuelve False si no existe o ya está ocupado."""
    if fila < 0 or fila >= len(sala) or columna < 0 or columna >= len(sala[0]):
        return False
    if sala[fila][columna] == "X":
        return False
    sala[fila][columna] = "X"
    return True


def convertir_asiento(texto):
    """Convierte un texto como B8 en [fila, columna] = [1, 7]. Devuelve None si no es válido."""
    texto = texto.strip().upper()
    if len(texto) < 2:
        return None
    letra = texto[0]
    numero_texto = texto[1:]
    if not numero_texto.isdigit():
        return None

    fila = -1
    for i in range(len(LETRAS)):
        if LETRAS[i] == letra:
            fila = i
    if fila == -1:
        return None

    columna = int(numero_texto) - 1
    return [fila, columna]


def contar_asientos_libres(sala):
    libres = 0
    for fila in sala:
        for asiento in fila:
            if asiento == "L":
                libres = libres + 1
    return libres


# ===== VALIDACIONES RECURSIVAS =====
# Si el dato es inválido, la función se llama a sí misma y vuelve a preguntar.
def pedir_entero_positivo(mensaje):
    entrada = input(mensaje).strip()
    if entrada.isdigit() and int(entrada) > 0:
        return int(entrada)
    print("Entrada inválida. Escribe un número mayor a 0.")
    return pedir_entero_positivo(mensaje)


def pedir_opcion_valida(mensaje, opciones_validas):
    entrada = input(mensaje).strip()
    if entrada.isdigit() and int(entrada) in opciones_validas:
        return int(entrada)
    print("Opción inválida. Intenta de nuevo.")
    return pedir_opcion_valida(mensaje, opciones_validas)


def pedir_si_no(mensaje):
    entrada = input(mensaje + " (s/n): ").strip().lower()
    if entrada == "s" or entrada == "si" or entrada == "sí":
        return True
    if entrada == "n" or entrada == "no":
        return False
    print("Responde 's' o 'n'.")
    return pedir_si_no(mensaje)


def pedir_cantidad(libres):
    """Pide cuántas boletas comprar, sin pasarse de los asientos libres."""
    cantidad = pedir_entero_positivo("¿Cuántas boletas deseas comprar? (máximo " + str(libres) + "): ")
    if cantidad > libres:
        print("Solo quedan " + str(libres) + " asientos libres.")
        return pedir_cantidad(libres)
    return cantidad


def pedir_asiento(sala):
    """Pide un asiento (ej. B5) y lo reserva. Si es inválido u ocupado, vuelve a pedir."""
    entrada = input("Ingresa el asiento que deseas (ej. B5): ").strip().upper()
    asiento = convertir_asiento(entrada)
    if asiento is None:
        print("Formato inválido. Usa una letra seguida de un número (ej. B5).")
        return pedir_asiento(sala)

    if not reservar(sala, asiento[0], asiento[1]):
        print("El asiento " + entrada + " no existe o ya está ocupado. Intenta otro.")
        return pedir_asiento(sala)

    print("Asiento " + entrada + " reservado con éxito.")
    return entrada


def disponibilidad_sala(sala):
    """Muestra la sala, pide cuántas boletas y los asientos. Devuelve la lista de asientos."""
    libres = contar_asientos_libres(sala)
    if libres == 0:
        print("Esta sala está llena.")
        return []

    mostrar_sala(sala)
    cantidad = pedir_cantidad(libres)
    asientos_comprados = []
    for i in range(cantidad):
        print("\n--- Selección de asiento " + str(i + 1) + " de " + str(cantidad) + " ---")
        asiento = pedir_asiento(sala)
        asientos_comprados.append(asiento)
        mostrar_sala(sala)
    return asientos_comprados
