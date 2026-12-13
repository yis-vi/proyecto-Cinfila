from datos import salas


# Creacion de salas (matrices)
# Aqui creamos solo una sala, recibe cuantas filas y columnas tiene y devuelve la matriz
def crear_sala(filas, columnas):
    sala = []
    for i in range(filas):
        fila = []
        for j in range(columnas):
            fila.append("L")
        sala.append(fila)
    return sala


# Aqui creamos las 5 salas, recorre el diccionario "salas" de datos.py para obtener los datos de filas y columnas
# y se los pasa a la funcion "crear_sala" para crear cada matriz
def crear_todas_las_salas():
    salas_estado = {}
    for numero, datos in salas.items():
        salas_estado[numero] = crear_sala(datos["filas"], datos["columnas"])
    return salas_estado


# Mostrar las salas por consola
def mostrar_sala(sala):
    encabezado = "    "

    # Mostrar los numeros de las columnas (empiezan desde 1, no 0)
    for numero in range(1, len(sala[0]) + 1):
        encabezado += f"{numero:3}"  # Reserva 3 espacios para que quede alineado
    print(encabezado)

    # Mostrar las letras de las filas
    for i in range(len(sala)):
        letra = chr(65 + i)  # 65 = "A", 66 = "B", etc.
        linea = f"{letra}   "
        for asientos in sala[i]:
            linea += f"{asientos:>3}"  # Alinea la letra a la derecha con el numero de columna
        print(linea)


# Funcion para reservar un asiento
def reservar(sala, fila, columna):
    # Revisa si la fila o la columna esta en el tamaño establecido de la sala
    if fila < 0 or fila >= len(sala) or columna < 0 or columna >= len(sala[0]):
        return False

    # Revisa si el asiento ya fue vendido
    if sala[fila][columna] == "X":
        return False

    # Si paso ambos filtros, marca el asiento y confirma la reserva
    sala[fila][columna] = "X"
    return True


# Funcion para convertir el asiento ingresado por el usuario (ej: B8 o A11) a numero de fila y columna
# Devuelve None si el formato no es valido
def convertir_asiento(texto):
    texto = texto.strip().upper()  # Quita espacios sobrantes y convierte a mayuscula

    # Debe tener al menos 2 caracteres (1 letra + 1 numero)
    if len(texto) < 2:
        return None

    letra = texto[0]
    numero_texto = texto[1:]  # El numero es todo lo que va despues de la primera letra

    # Verifica que el primero sea una letra (A-Z) y el resto sean solo digitos
    if not ("A" <= letra <= "Z") or not numero_texto.isdigit():
        return None

    # ord devuelve el codigo numerico de la letra
    fila = ord(letra) - ord("A")
    columna = int(numero_texto) - 1

    return fila, columna


# Funcion para contar los asientos libres
def contar_asientos_libres(sala):
    libres = 0
    for fila in sala:
        for asiento in fila:
            if asiento == "L":
                libres += 1
    return libres


# Funcion recursiva para validar que la respuesta sea un numero entero positivo
def pedir_entero_positivo(mensaje):
    entrada = input(mensaje).strip()
    if entrada.isdigit() and int(entrada) > 0:
        return int(entrada)
    print("Entrada inválida. Por favor escribe un número mayor a 0.")
    return pedir_entero_positivo(mensaje)


# Funcion recursiva para validar opciones numericas de un menu
def pedir_opcion_valida(mensaje, opciones_validas):
    entrada = input(mensaje).strip()
    if entrada.isdigit() and int(entrada) in opciones_validas:
        return int(entrada)
    print("Opción inválida. Intenta de nuevo.")
    return pedir_opcion_valida(mensaje, opciones_validas)


# Funcion recursiva para preguntas de si o no
def pedir_si_no(mensaje):
    entrada = input(f"{mensaje} (s/n): ").strip().lower()
    if entrada in ("s", "si", "sí"):
        return True
    if entrada in ("n", "no"):
        return False
    print("Entrada inválida. Responde 's' o 'n'.")
    return pedir_si_no(mensaje)


# Garantiza que el cliente no compre mas boletas de las que quedan libres en la sala
def pedir_cantidad(libres):
    cantidad = pedir_entero_positivo(f"¿Cuántas boletas deseas comprar? (máximo {libres}): ")
    if cantidad > libres:
        print(f"Solo quedan {libres} asientos libres.")
        return pedir_cantidad(libres)
    return cantidad


# Funcion para pedir el asiento y marcarlo como vendido distinguiendo cada tipo de error
def pedir_asiento(sala):
    entrada = input("Ingresa el asiento que deseas (ej. B5): ").strip().upper()
    asiento = convertir_asiento(entrada)

    # 1. Validar formato (letra + numero)
    if asiento is None:
        print("Formato inválido. Usa una letra seguida de un número (ej. B5).")
        return pedir_asiento(sala)

    fila, columna = asiento

    # 2. Validar que el asiento exista dentro de los limites de la sala
    if fila < 0 or fila >= len(sala) or columna < 0 or columna >= len(sala[0]):
        ultima_fila = chr(65 + len(sala) - 1)
        print(f"El asiento {entrada} no existe en esta sala (filas A-{ultima_fila}, columnas 1-{len(sala[0])}).")
        return pedir_asiento(sala)

    # 3. Validar si el asiento ya esta ocupado
    if sala[fila][columna] == "X":
        print(f"El asiento {entrada} ya está ocupado. Por favor elige otro.")
        return pedir_asiento(sala)

    # 4. Si paso todos los filtros, reservar
    reservar(sala, fila, columna)
    print(f"Asiento {entrada} reservado con éxito.")
    return entrada


# Funcion para mostrar la disponibilidad de asientos de una sala
def disponibilidad_sala(sala):
    libres = contar_asientos_libres(sala)
    if libres == 0:
        print("Esta sala está llena.")
        return []

    mostrar_sala(sala)
    cantidad = pedir_cantidad(libres)
    asientos_comprados = []

    for i in range(cantidad):
        print(f"\n--- Selección de asiento {i + 1} de {cantidad} ---")
        asiento = pedir_asiento(sala)
        asientos_comprados.append(asiento)
        mostrar_sala(sala)

    return asientos_comprados
