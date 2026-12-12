# rol_admin.py - Modo administrador (protegido con contraseña)
# Responsable: Karen

from datos import precios_boletas, peliculas, salas, combos, CONTRASENA_ADMIN
from salas import crear_sala, pedir_opcion_valida, pedir_entero_positivo, pedir_si_no
from ventas import reporte_ventas
from archivos import guardar_todo


def reiniciar_sala(salas_estado, id_sala):
    """Deja todos los asientos de una sala libres."""
    if id_sala in salas_estado:
        filas = salas[id_sala]["filas"]
        columnas = salas[id_sala]["columnas"]
        salas_estado[id_sala] = crear_sala(filas, columnas)


def ver_informacion_actual():
    print("\n--- ESTADO ACTUAL DEL CINE ---")

    print("\n[Precios de boletas]")
    for formato, precio in precios_boletas.items():
        print("  - Formato " + formato + ": $" + str(precio))

    print("\n[Películas en cartelera]")
    for id_p, info in peliculas.items():
        print("  " + str(id_p) + ". " + info["Titulo"] + " | " + str(info["duracion"]) + " min | +"
              + str(info["clasificacion"]) + " | " + info["formato"] + " | Sala " + str(info["sala"]))

    print("\n[Salas]")
    for id_s, info in salas.items():
        print("  Sala " + str(id_s) + ": " + info["tipo"] + " (" + str(info["filas"])
              + " filas x " + str(info["columnas"]) + " columnas)")

    print("\n[Combos de confitería]")
    for id_c, info in combos.items():
        print("  " + str(id_c) + ". " + info["nombre"] + " (" + info["incluye"] + ") -> $" + str(info["precio"]))


def modificar_precios():
    print("\n--- MODIFICAR PRECIOS ---")
    print("1. Precio de boletas (2D, 3D, 4D)")
    print("2. Precio de combos")
    sub_opcion = pedir_opcion_valida("Selecciona una opción: ", [1, 2])

    if sub_opcion == 1:
        for formato, precio in precios_boletas.items():
            print("Formato " + formato + ": $" + str(precio))
        formato_elegido = input("Escribe el formato a modificar (2D, 3D o 4D): ").strip().upper()
        if formato_elegido in precios_boletas:
            precios_boletas[formato_elegido] = pedir_entero_positivo("Nuevo precio para " + formato_elegido + ": ")
            print("Nuevo precio de " + formato_elegido + ": $" + str(precios_boletas[formato_elegido]))
        else:
            print("Error: ese formato no existe.")
    else:
        for id_c, info in combos.items():
            print(str(id_c) + ". " + info["nombre"] + " - Actual: $" + str(info["precio"]))
        id_combo = pedir_opcion_valida("ID del combo a modificar: ", list(combos.keys()))
        combos[id_combo]["precio"] = pedir_entero_positivo("Nuevo precio para " + combos[id_combo]["nombre"] + ": ")
        print("Precio del combo actualizado.")


def pedir_datos_pelicula():
    """Pide los datos de una película. Devuelve un diccionario, o None si algo es inválido."""
    titulo = input("Título de la película: ").strip().replace(";", ",")  # ";" separa los campos en el archivo
    if titulo == "":
        print("Error: el título no puede estar vacío.")
        return None
    duracion = pedir_entero_positivo("Duración en minutos: ")
    clasificacion = pedir_entero_positivo("Clasificación de edad (ej. 7, 12, 15, 18): ")
    formato = input("Formato (2D, 3D, 4D): ").strip().upper()
    if formato not in precios_boletas:
        print("Error: formato no válido.")
        return None
    sala = pedir_opcion_valida("Número de sala asignada: ", list(salas.keys()))
    return {"Titulo": titulo, "duracion": duracion, "clasificacion": clasificacion,
            "formato": formato, "sala": sala}


def eliminar_pelicula(salas_estado):
    print("\n--- ELIMINAR PELÍCULA ---")
    if len(peliculas) <= 1:
        print("No se puede eliminar: debe quedar al menos una película en cartelera.")
        return

    for id_p, info in peliculas.items():
        print(str(id_p) + ". " + info["Titulo"] + " (Formato: " + info["formato"]
              + " | Sala: " + str(info["sala"]) + ")")

    id_p = pedir_opcion_valida("ID de la película a eliminar: ", list(peliculas.keys()))
    titulo = peliculas[id_p]["Titulo"]
    sala_liberada = peliculas[id_p]["sala"]

    if not pedir_si_no("¿Seguro que deseas eliminar '" + titulo + "'?"):
        print("Operación cancelada.")
        return

    del peliculas[id_p]

    # Solo se reinician los asientos si ninguna otra película usa esa sala
    sala_en_uso = False
    for info in peliculas.values():
        if info["sala"] == sala_liberada:
            sala_en_uso = True
    if not sala_en_uso:
        reiniciar_sala(salas_estado, sala_liberada)

    print("Película '" + titulo + "' eliminada. La sala " + str(sala_liberada) + " quedó disponible.")


def gestionar_peliculas(salas_estado):
    print("\n--- GESTIÓN DE PELÍCULAS ---")
    for id_p, info in peliculas.items():
        print(str(id_p) + ". " + info["Titulo"] + " (Formato: " + info["formato"] + " | Sala: " + str(info["sala"]) + ")")
    print("\n1. Cambiar los datos de una película")
    print("2. Agregar una película nueva")
    print("3. Eliminar una película")
    accion = pedir_opcion_valida("Selecciona una opción: ", [1, 2, 3])

    if accion == 1:
        id_p = pedir_opcion_valida("ID de la película a cambiar: ", list(peliculas.keys()))
        sala_anterior = peliculas[id_p]["sala"]
        nuevos_datos = pedir_datos_pelicula()
        if nuevos_datos is None:
            return
        peliculas[id_p] = nuevos_datos
        # se reinician las salas para no dejar sillas ocupadas de otra función
        reiniciar_sala(salas_estado, sala_anterior)
        reiniciar_sala(salas_estado, nuevos_datos["sala"])
        print("Película #" + str(id_p) + " actualizada.")
    elif accion == 2:
        if len(peliculas) > 0:
            nuevo_id = max(list(peliculas.keys())) + 1
        else:
            nuevo_id = 1
        nuevos_datos = pedir_datos_pelicula()
        if nuevos_datos is None:
            return
        peliculas[nuevo_id] = nuevos_datos
        reiniciar_sala(salas_estado, nuevos_datos["sala"])
        print("Película '" + nuevos_datos["Titulo"] + "' agregada.")
    else:
        eliminar_pelicula(salas_estado)


def gestionar_salas(salas_estado):
    print("\n--- GESTIÓN DE SALAS ---")
    print("1. Reasignar la sala de una película")
    print("2. Cambiar el tipo de una sala")
    print("3. Reiniciar los asientos de una sala")
    accion = pedir_opcion_valida("Selecciona una opción: ", [1, 2, 3])

    if accion == 1:
        for id_p, info in peliculas.items():
            print(str(id_p) + ". " + info["Titulo"] + " -> Sala actual: " + str(info["sala"]))
        id_p = pedir_opcion_valida("ID de la película: ", list(peliculas.keys()))
        sala_anterior = peliculas[id_p]["sala"]
        nueva_sala = pedir_opcion_valida("Número de la nueva sala: ", list(salas.keys()))
        peliculas[id_p]["sala"] = nueva_sala
        reiniciar_sala(salas_estado, sala_anterior)
        reiniciar_sala(salas_estado, nueva_sala)
        print("Ahora '" + peliculas[id_p]["Titulo"] + "' se proyecta en la sala " + str(nueva_sala) + ".")
    elif accion == 2:
        for id_s, info in salas.items():
            print("Sala " + str(id_s) + ": " + info["tipo"])
        id_s = pedir_opcion_valida("Número de la sala a modificar: ", list(salas.keys()))
        nuevo_tipo = input("Nuevo tipo (ej. 2D convencional, DINAMAX 4D): ").strip().replace(";", ",")
        if nuevo_tipo == "":
            print("Error: el tipo no puede estar vacío.")
        else:
            salas[id_s]["tipo"] = nuevo_tipo
            print("Sala " + str(id_s) + " actualizada a '" + nuevo_tipo + "'.")
    else:
        id_s = pedir_opcion_valida("Número de la sala a reiniciar: ", list(salas.keys()))
        reiniciar_sala(salas_estado, id_s)
        print("Asientos de la sala " + str(id_s) + " reiniciados.")


def menu_administrador(salas_estado):
    """Pide la contraseña y mantiene el menú abierto hasta que el administrador sale."""
    print("\n==========================================")
    print("          ACCESO DE ADMINISTRADOR")
    print("==========================================")
    clave = input("Ingresa la contraseña: ")
    if clave != CONTRASENA_ADMIN:
        print("Acceso denegado: contraseña incorrecta.")
        return

    salir = False
    while not salir:
        print("\n--- MENÚ ADMINISTRADOR ---")
        print("1. Ver estado actual del cine")
        print("2. Modificar precios")
        print("3. Gestionar películas")
        print("4. Gestionar salas")
        print("5. Ver reporte de ventas")
        print("6. Salir al menú principal")
        opcion = pedir_opcion_valida("Selecciona una opción: ", [1, 2, 3, 4, 5, 6])

        if opcion == 1:
            ver_informacion_actual()
        elif opcion == 2:
            modificar_precios()
            guardar_todo(salas_estado)  # cada cambio queda guardado en los archivos
        elif opcion == 3:
            gestionar_peliculas(salas_estado)
            guardar_todo(salas_estado)
        elif opcion == 4:
            gestionar_salas(salas_estado)
            guardar_todo(salas_estado)
        elif opcion == 5:
            reporte_ventas()
        else:
            print("Saliendo del modo administrador...")
            salir = True
