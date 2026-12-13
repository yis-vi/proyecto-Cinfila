# archivos.py - Guardar y leer los datos del cine en archivos .txt
# Responsable: Karen
# Cada dato va en una línea y sus campos se separan con ";"
#
# OJO: los diccionarios (peliculas, combos, etc.) viven en datos.py y los demás
# archivos los importan. Por eso aquí se llenan "por dentro" (clear() y luego
# se agregan los datos) y no se reemplazan por un diccionario nuevo.

from datos import precios_boletas, peliculas, salas, combos
from salas import crear_todas_las_salas


def asegurar_archivo(ruta):
    """Si el archivo no existe lo crea vacío. El modo "a" no borra lo que ya haya."""
    archivo = open(ruta, "a")
    archivo.close()


def leer_lineas(ruta):
    """Devuelve la lista de líneas con datos de un archivo (sin líneas vacías)."""
    asegurar_archivo(ruta)
    archivo = open(ruta, "r")
    todas = archivo.readlines()
    archivo.close()
    lineas = []
    for linea in todas:
        if linea.strip() != "":
            lineas.append(linea.strip())
    return lineas


# ===== PRECIOS DE BOLETAS =====
def guardar_precios():
    archivo = open("precios.txt", "w")
    for formato, precio in precios_boletas.items():
        archivo.write(formato + ";" + str(precio) + "\n")
    archivo.close()


def cargar_precios():
    lineas = leer_lineas("precios.txt")
    if len(lineas) == 0:
        return  # primera vez: se quedan los datos de datos.py
    precios_boletas.clear()
    for linea in lineas:
        partes = linea.split(";")
        precios_boletas[partes[0]] = int(partes[1])


# ===== PELÍCULAS =====
def guardar_peliculas():
    archivo = open("peliculas.txt", "w")
    for id_p, p in peliculas.items():
        archivo.write(str(id_p) + ";" + p["Titulo"] + ";" + str(p["duracion"]) + ";"
                      + str(p["clasificacion"]) + ";" + p["formato"] + ";"
                      + str(p["sala"]) + "\n")
    archivo.close()


def cargar_peliculas():
    lineas = leer_lineas("peliculas.txt")
    if len(lineas) == 0:
        return
    peliculas.clear()
    for linea in lineas:
        partes = linea.split(";")
        peliculas[int(partes[0])] = {
            "Titulo": partes[1],
            "duracion": int(partes[2]),
            "clasificacion": int(partes[3]),
            "formato": partes[4],
            "sala": int(partes[5]),
        }


# ===== COMBOS =====
def guardar_combos():
    archivo = open("combos.txt", "w")
    for id_c, c in combos.items():
        archivo.write(str(id_c) + ";" + c["nombre"] + ";" + c["incluye"] + ";"
                      + str(c["precio"]) + "\n")
    archivo.close()


def cargar_combos():
    lineas = leer_lineas("combos.txt")
    if len(lineas) == 0:
        return
    combos.clear()
    for linea in lineas:
        partes = linea.split(";")
        combos[int(partes[0])] = {
            "nombre": partes[1],
            "incluye": partes[2],
            "precio": int(partes[3]),
        }


# ===== CONFIGURACIÓN DE LAS SALAS (tipo, filas, columnas) =====
def guardar_config_salas():
    archivo = open("salas.txt", "w")
    for id_s, s in salas.items():
        archivo.write(str(id_s) + ";" + s["tipo"] + ";" + str(s["filas"]) + ";"
                      + str(s["columnas"]) + "\n")
    archivo.close()


def cargar_config_salas():
    lineas = leer_lineas("salas.txt")
    if len(lineas) == 0:
        return
    salas.clear()
    for linea in lineas:
        partes = linea.split(";")
        salas[int(partes[0])] = {
            "tipo": partes[1],
            "filas": int(partes[2]),
            "columnas": int(partes[3]),
        }


# ===== ASIENTOS DE CADA SALA (la matriz) =====
# Cada sala se guarda en "asientos_sala_N.txt": una fila por línea, por ejemplo LLXL
def guardar_sala(sala, id_sala):
    archivo = open("asientos_sala_" + str(id_sala) + ".txt", "w")
    for fila in sala:
        texto = ""
        for asiento in fila:
            texto = texto + asiento
        archivo.write(texto + "\n")
    archivo.close()


def cargar_sala(sala, id_sala):
    """Copia a la matriz los asientos guardados. Si no hay archivo, todo queda libre."""
    lineas = leer_lineas("asientos_sala_" + str(id_sala) + ".txt")
    for i in range(len(lineas)):
        if i < len(sala):
            for j in range(len(lineas[i])):
                if j < len(sala[i]):
                    sala[i][j] = lineas[i][j]


# ===== TODO JUNTO =====
def guardar_todo(salas_estado):
    guardar_precios()
    guardar_peliculas()
    guardar_combos()
    guardar_config_salas()
    for id_s, sala in salas_estado.items():
        guardar_sala(sala, id_s)


def cargar_todo():
    """Carga los datos guardados y devuelve el estado de las salas (matrices)."""
    cargar_precios()
    cargar_peliculas()
    cargar_combos()
    cargar_config_salas()
    salas_estado = crear_todas_las_salas()  # matrices nuevas, todo libre
    for id_s, sala in salas_estado.items():
        cargar_sala(sala, id_s)  # se marcan las sillas ocupadas que estaban guardadas
    return salas_estado
