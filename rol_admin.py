#importamos los diccionarios iniciales y la clave del administrador desde datos.py
from datos import precios_boletas, peliculas, salas, combos, CONTRASENA_ADMIN
#importamos las funciones de validacion numerica desde ventas.py
from ventas import pedir_opcion_valida, pedir_entero_positivo
#importamos crear_sala para reconstruir matrices de asientos libres
from salas import crear_sala

#para reiniciar todos los asientos de una sala a L
def reiniciar_sala(salas_estado, id_sala):
    #que exista el diccionario de estados y que la sala este cargada en el
    if salas_estado is not None and id_sala in salas_estado:
        #obtener filas y columnas configuradas para esa sala en datos.py
        filas = salas[id_sala]["filas"]
        columnas = salas[id_sala]["columnas"]
        #reemplazar la matriz actual por una nueva llena de L
        salas_estado[id_sala] = crear_sala(filas, columnas)


#para mostrar en consola los precios, cartelera, salas y combos actuales
def ver_informacion_actual():
    print("\n--- ESTADO ACTUAL DEL CINE ---")
    print("\n[Precios de Boletas]")
    #recorrer formato y precio para mostrarlos con separador de miles
    for formato, precio in precios_boletas.items():
        print(f"  - Formato {formato}: ${precio:,}")


    print("\n[Peliculas en Cartelera]")
    #recorrer cada pelicula por su id y mostramos sus datos principales
    for id_p, info in peliculas.items():
        print(f"  {id_p}. {info['Titulo']} | Duracion: {info['duracion']} min | +{info['clasificacion']} | Formato: {info['formato']} | Sala: {info['sala']}")


    print("\n[Salas Configuradas]")
    #mostrara tipo y dimensiones de cada sala registrada
    for id_s, info in salas.items():
        print(f"  Sala {id_s}: {info['tipo']} ({info['filas']} filas x {info['columnas']} columnas)")


    print("\n[Combos de Confiteria]")
    #listar los combos disponibles con su contenido y precio actual
    for id_c, info in combos.items():
        print(f"  {id_c}. {info['nombre']} ({info['incluye']}) -> ${info['precio']:,}")


#para cambiar el precio de un formato de boleta o de un combo
def modificar_precios():
    print("\n--- MODIFICAR PRECIOS ---")
    print("1. Precio de boletas (2D, 3D, 4D)")
    print("2. Precio de combos de confiteria")
    #validar que el usuario elija unicamente 1 o 2
    sub_opcion = pedir_opcion_valida("Seleccione una opcion: ", [1, 2])

    if sub_opcion == 1:
        #mostrar precios actuales antes de pedir el formato a editar
        for formato, precio in precios_boletas.items():
            print(f"Formato {formato}: ${precio:,}")
        formato_elegido = input("Escriba el formato a modificar (2D, 3D o 4D): ").strip().upper()
        #comprobar que el formato exista en precios_boletas
        if formato_elegido in precios_boletas:
            nuevo_precio = pedir_entero_positivo(f"Ingrese el nuevo precio para {formato_elegido}: ")
            precios_boletas[formato_elegido] = nuevo_precio
            print(f"Nuevo precio de {formato_elegido}: ${precios_boletas[formato_elegido]:,}")
        else:
            print("Error: Ese formato no existe.")


    elif sub_opcion == 2:
        #mostrar los combos con su id para elegir cual actualizar
        for id_c, datos_c in combos.items():
            print(f"{id_c}. {datos_c['nombre']} - Actual: ${datos_c['precio']:,}")
        id_combo = pedir_opcion_valida("Ingrese el ID del combo a modificar: ", list(combos.keys()))
        nuevo_precio = pedir_entero_positivo(f"Ingrese el nuevo precio para '{combos[id_combo]['nombre']}': ")
        #actualizar unicamente la clave "precio" del combo seleccionado
        combos[id_combo]["precio"] = nuevo_precio
        print("Precio del combo actualizado con exito.")

#para editar una pelicula existente o agrega una nueva a la cartelera
def gestionar_peliculas(salas_estado=None):
    print("\n--- GESTION DE PELICULAS ---")
    for id_p, datos_p in peliculas.items():
        print(f"{id_p}. {datos_p['Titulo']} (Formato: {datos_p['formato']} | Sala: {datos_p['sala']})")


    print("\n1. Cambiar datos de una pelicula existente")
    print("2. Agregar una pelicula nueva")
    accion = pedir_opcion_valida("Seleccione una opcion: ", [1, 2])


    if accion == 1:
        id_p = pedir_opcion_valida("Ingrese el ID de la pelicula a cambiar: ", list(peliculas.keys()))
        #guardar la sala anterior por si cambia de sala y hay que limpiar sillas
        sala_anterior = peliculas[id_p]["sala"]
        nuevo_titulo = input("Nuevo titulo de la pelicula: ").strip()
        nueva_duracion = pedir_entero_positivo("Duracion en minutos: ")
        nueva_clasif = pedir_entero_positivo("Clasificacion de edad (ej. 7, 12, 15, 18): ")
        nuevo_formato = input("Formato (2D, 3D, 4D): ").strip().upper()
        #validar que el formato exista en precios_boletas para evitar errores al cobrar
        if nuevo_formato not in precios_boletas:
            print("Error: Formato no valido.")
            return
        nueva_sala = pedir_opcion_valida("Numero de sala asignada: ", list(salas.keys()))


        #reemplazar los datos de la pelicula con los nuevos valores
        peliculas[id_p] = {
            "Titulo": nuevo_titulo,
            "duracion": nueva_duracion,
            "clasificacion": nueva_clasif,
            "formato": nuevo_formato,
            "sala": nueva_sala,
        }
        #reiniciar sala anterior y nueva para evitar sillas ocupadas de otra funcion
        reiniciar_sala(salas_estado, sala_anterior)
        reiniciar_sala(salas_estado, nueva_sala)
        print(f"Pelicula #{id_p} actualizada con exito.")


    elif accion == 2:
        #calcular el siguiente id disponible sumando 1 al mayor actual (o 1 si esta vacio)
        nuevo_id = max(peliculas.keys()) + 1 if peliculas else 1
        titulo = input("Titulo de la nueva pelicula: ").strip()
        duracion = pedir_entero_positivo("Duracion en minutos: ")
        clasif = pedir_entero_positivo("Clasificacion de edad (ej. 7, 12, 15, 18): ")
        formato = input("Formato (2D, 3D, 4D): ").strip().upper()
        if formato not in precios_boletas:
            print("Error: Formato no valido.")
            return
        sala = pedir_opcion_valida("Numero de sala asignada: ", list(salas.keys()))


        peliculas[nuevo_id] = {
            "Titulo": titulo,
            "duracion": duracion,
            "clasificacion": clasif,
            "formato": formato,
            "sala": sala,
        }
        #dejar limpia la sala asignada para la nueva pelicula
        reiniciar_sala(salas_estado, sala)
        print(f"Pelicula '{titulo}' agregada con exito.")


#para reasignar la sala de una pelicula, cambia el tipo de sala o reinicia sus asientos
def gestionar_salas(salas_estado=None):
    print("\n--- GESTION DE SALAS ---")
    print("1. Reasignar la sala de una pelicula")
    print("2. Cambiar el tipo de tecnologia de una sala")
    print("3. Reiniciar asientos de una sala")
    accion = pedir_opcion_valida("Seleccione una opcion: ", [1, 2, 3])

    if accion == 1:
        for id_p, datos_p in peliculas.items():
            print(f"{id_p}. {datos_p['Titulo']} -> Sala actual: {datos_p['sala']} ({datos_p['formato']})")
        id_p = pedir_opcion_valida("Ingrese el ID de la pelicula: ", list(peliculas.keys()))
        sala_anterior = peliculas[id_p]["sala"]
        nueva_sala = pedir_opcion_valida("Ingrese el numero de la nueva sala: ", list(salas.keys()))
        peliculas[id_p]["sala"] = nueva_sala
        #reiniciar ambas salas involucradas al mover la pelicula
        reiniciar_sala(salas_estado, sala_anterior)
        reiniciar_sala(salas_estado, nueva_sala)
        print(f"Ahora '{peliculas[id_p]['Titulo']}' se proyectara en la Sala {nueva_sala}.")


    elif accion == 2:
        for id_s, datos_s in salas.items():
            print(f"Sala {id_s}: {datos_s['tipo']} ({datos_s['filas']}x{datos_s['columnas']})")
        id_s = pedir_opcion_valida("Ingrese el numero de sala a modificar: ", list(salas.keys()))
        nuevo_tipo = input("Ingrese el nuevo tipo (ej. 2D convencional, 3D convencional, DINAMAX 4D): ").strip()
        salas[id_s]["tipo"] = nuevo_tipo
        print(f"Sala {id_s} actualizada a '{nuevo_tipo}'.")


    elif accion == 3:
        id_s = pedir_opcion_valida("Ingrese el numero de sala a reiniciar: ", list(salas.keys()))
        reiniciar_sala(salas_estado, id_s)
        print(f"Asientos de la Sala {id_s} reiniciados a libres ('L').")

#para valida la clave de acceso y mantiene activo el menu del administrador hasta salir
def menu_administrador(salas_estado=None):
    print("\n==========================================")
    print("       ACCESO DE ADMINISTRADOR")
    print("==========================================")
    clave = input("Ingrese la contraseña: ")
    #si la clave no coincide, cortamos la funcion y no mostramos el menu
    if clave != CONTRASENA_ADMIN:
        print("Acceso denegado: Contraseña incorrecta.")
        return


    #mantener el ciclo abierto para hacer varios cambios seguidos hasta elegir salir
    while True:
        print("\n--- MENU ADMINISTRADOR ---")
        print("1. Ver estado actual del cine")
        print("2. Modificar precios (boletas o combos)")
        print("3. Gestionar peliculas (editar o agregar)")
        print("4. Gestionar salas (reasignar, tipo o reiniciar)")
        print("5. Salir al menu principal")


        opcion = pedir_opcion_valida("Seleccione una opcion: ", [1, 2, 3, 4, 5])
        if opcion == 1:
            ver_informacion_actual()
        elif opcion == 2:
            modificar_precios()
        elif opcion == 3:
            gestionar_peliculas(salas_estado)
        elif opcion == 4:
            gestionar_salas(salas_estado)
        elif opcion == 5:
            print("Saliendo del modo administrador...")
            break