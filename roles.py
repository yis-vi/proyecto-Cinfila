# Importamos los diccionarios iniciales desde datos.py para poder consultarlos y modificarlos
from datos import precios_boletas, peliculas, salas, combos


# [PENDIENTE - ARCHIVO persistencia.py]
# Aqui se debera importar una funcion como 'guardar_cambios()' que escriba los diccionarios
# actualizados en un archivo (JSON o CSV) para que los cambios del administrador no se borren
# cuando se cierre el programa.

# [PENDIENTE - ARCHIVO salas.py]
# Si el administrador cambia una pelicula de sala o reinicia funciones, se necesitara llamar a
# 'crear_sala(filas, columnas)' para limpiar las "X" y dejar todos los asientos en "L" otra vez.

# [PENDIENTE - ARCHIVO reportes.py]
# Aqui se conectara una funcion que lea el archivo de ventas generado por el rol Cliente
# usando Pandas y NumPy para mostrar ganancias totales y combos mas vendidos.


# Función auxiliar para mostrar el estado actual de los 3 items que controla el admin
def ver_informacion_actual():
    print("\n--- ESTADO ACTUAL DEL CINE ---")
    
    # 1. Mostrar precios de boletas
    print("\n[Precios de Boletas]")
    for formato, precio in precios_boletas.items():
        print(f"  - Formato {formato}: ${precio:,}")  # :, agrega separador de miles

    # 2. Mostrar cartelera de peliculas
    print("\n[Peliculas en Cartelera]")
    for id_p, info in peliculas.items():
        print(f"  {id_p}. {info['Titulo']} | Duracion: {info['duracion']} min | +{info['clasificacion']} | Formato: {info['formato']} | Sala: {info['sala']}")

    # 3. Mostrar salas disponibles
    print("\n[Salas Configuradas]")
    for id_s, info in salas.items():
        print(f"  Sala {id_s}: {info['tipo']} ({info['filas']} filas x {info['columnas']} columnas)")

    # 4. Mostrar combos de confiteria
    print("\n[Combos de Confiteria]")
    for id_c, info in combos.items():
        print(f"  {id_c}. {info['nombre']} ({info['incluye']}) -> ${info['precio']:,}")


# Lógica para cambiar precios de boletas o de combos
def modificar_precios():
    print("\n¿Que precios desea modificar?")
    print("1. Precio de boletas (2D, 3D, 4D)")
    print("2. Precio de combos de confiteria")
    sub_opcion = input("Seleccione una opcion: ")

    if sub_opcion == "1":
        # Mostramos los formatos actuales antes de pedir el cambio
        for formato, precio in precios_boletas.items():
            print(f"Formato {formato}: ${precio:,}")
        
        formato_elegido = input("Escriba el formato a modificar (2D, 3D o 4D): ").strip().upper()
        
        # Verificamos que la llave exista dentro del diccionario precios_boletas
        if formato_elegido in precios_boletas:
            nuevo_precio = int(input(f"Ingrese el nuevo precio para {formato_elegido}: "))
            precios_boletas[formato_elegido] = nuevo_precio  # Sobrescribimos el valor en el diccionario
            print(f"¡Listo! Nuevo precio de {formato_elegido}: ${precios_boletas[formato_elegido]:,}")
            
            # [PENDIENTE]: Llamar aqui a guardar_cambios() para guardar en archivo
        else:
            print("Error: Ese formato no existe en datos.py.")

    elif sub_opcion == "2":
        # Recorremos el diccionario de combos para mostrar sus IDs y precios actuales
        for id_c, datos_c in combos.items():
            print(f"{id_c}. {datos_c['nombre']} - Actual: ${datos_c['precio']:,}")
        
        id_combo = int(input("Ingrese el numero (ID) del combo a modificar: "))
        
        if id_combo in combos:
            nuevo_precio = int(input(f"Ingrese el nuevo precio para '{combos[id_combo]['nombre']}': "))
            combos[id_combo]["precio"] = nuevo_precio  # Actualizamos solo la llave "precio" de ese combo
            print("¡Precio del combo actualizado con exito!")
            
            # [PENDIENTE]: Llamar aqui a guardar_cambios() para guardar en archivo
        else:
            print("Error: ID de combo no encontrado.")
    else:
        print("Opcion no valida.")


# Lógica para editar una pelicula existente o agregar una nueva a la cartelera
def gestionar_peliculas():
    print("\n--- GESTION DE PELICULAS ---")
    for id_p, datos_p in peliculas.items():
        print(f"{id_p}. {datos_p['Titulo']} (Formato: {datos_p['formato']} | Sala: {datos_p['sala']})")

    print("\n1. Cambiar datos de una pelicula existente")
    print("2. Agregar una pelicula nueva")
    accion = input("Seleccione una opcion: ")

    if accion == "1":
        id_p = int(input("Ingrese el ID de la pelicula que desea cambiar: "))
        if id_p in peliculas:
            # Pedimos los nuevos datos para reemplazar la pelicula de esa posicion
            nuevo_titulo = input("Nuevo titulo de la pelicula: ")
            nueva_duracion = int(input("Duracion en minutos: "))
            nueva_clasif = int(input("Clasificacion de edad (ej. 7, 12, 15, 18): "))
            nuevo_formato = input("Formato (2D, 3D, 4D): ").strip().upper()
            nueva_sala = int(input("Numero de sala asignada (1 a 5): "))

            # Validamos que la sala exista en el diccionario salas de datos.py
            if nueva_sala in salas:
                # Reemplazamos todo el diccionario interno de esa pelicula
                peliculas[id_p] = {
                    "Titulo": nuevo_titulo,
                    "duracion": nueva_duracion,
                    "clasificacion": nueva_clasif,
                    "formato": nuevo_formato,
                    "sala": nueva_sala
                }
                print(f"¡Pelicula #{id_p} actualizada correctamente!")

                # [PENDIENTE - CONEXION CON salas.py]:
                # Como cambio la pelicula, las sillas ocupadas ("X") de la funcion anterior deben reiniciarse.
                # Ejemplo futuro: salas_estado[nueva_sala] = crear_sala(salas[nueva_sala]["filas"], salas[nueva_sala]["columnas"])
                
                # [PENDIENTE - CONEXION CON persistencia.py]:
                # guardar_cambios()
            else:
                print("Error: La sala ingresada no existe.")
        else:
            print("Error: Ese ID de pelicula no existe.")

    elif accion == "2":
        # Calculamos el siguiente ID disponible tomando el numero mayor actual + 1
        nuevo_id = max(peliculas.keys()) + 1
        print(f"Creando pelicula con ID #{nuevo_id}...")
        
        titulo = input("Titulo de la nueva pelicula: ")
        duracion = int(input("Duracion en minutos: "))
        clasif = int(input("Clasificacion de edad (ej. 7, 12, 15, 18): "))
        formato = input("Formato (2D, 3D, 4D): ").strip().upper()
        sala = int(input("Numero de sala asignada (1 a 5): "))

        if sala in salas:
            # Agregamos una nueva llave al diccionario principal 'peliculas'
            peliculas[nuevo_id] = {
                "Titulo": titulo,
                "duracion": duracion,
                "clasificacion": clasif,
                "formato": formato,
                "sala": sala
            }
            print(f"¡Pelicula '{titulo}' agregada a la cartelera con exito!")
            # [PENDIENTE]: Llamar a guardar_cambios()
        else:
            print("Error: La sala ingresada no existe.")
    else:
        print("Opcion no valida.")


# Lógica para cambiar qué sala tiene asignada una película o modificar el tipo de sala
def gestionar_salas():
    print("\n--- GESTION DE SALAS ---")
    print("1. Reasignar la sala de una pelicula")
    print("2. Cambiar el tipo de tecnologia de una sala (ej. 2D a 3D)")
    accion = input("Seleccione una opcion: ")

    if accion == "1":
        # Mostramos que sala tiene cada pelicula actualmente
        for id_p, datos_p in peliculas.items():
            print(f"{id_p}. {datos_p['Titulo']} -> Sala actual: {datos_p['sala']} ({datos_p['formato']})")
        
        id_p = int(input("Ingrese el ID de la pelicula a mover de sala: "))
        if id_p in peliculas:
            nueva_sala = int(input("Ingrese el numero de la nueva sala (1 a 5): "))
            if nueva_sala in salas:
                peliculas[id_p]["sala"] = nueva_sala  # Modificamos solo la llave "sala"
                print(f"¡Ahora '{peliculas[id_p]['Titulo']}' se proyectara en la Sala {nueva_sala}!")
                
                # [PENDIENTE - CONEXION CON salas.py]:
                # Aqui se debe verificar que no haya clientes comprando en esa sala o reiniciar su matriz de asientos.
            else:
                print("Error: Esa sala no existe.")
        else:
            print("Error: Pelicula no encontrada.")

    elif accion == "2":
        for id_s, datos_s in salas.items():
            print(f"Sala {id_s}: {datos_s['tipo']} ({datos_s['filas']}x{datos_s['columnas']})")
        
        id_s = int(input("Ingrese el numero de sala a modificar: "))
        if id_s in salas:
            nuevo_tipo = input("Ingrese el nuevo tipo (ej. 2D convencional, 3D convencional, DINAMAX 4D): ")
            salas[id_s]["tipo"] = nuevo_tipo  # Actualizamos el tipo de sala en el diccionario
            print(f"¡Sala {id_s} actualizada a '{nuevo_tipo}'!")
            # [PENDIENTE]: Llamar a guardar_cambios()
        else:
            print("Error: Sala no encontrada.")
    else:
        print("Opcion no valida.")


# Función principal del rol Administrador (con validación de contraseña)
def menu_administrador():
    # [PENDIENTE]: Esta contraseña podria guardarse en datos.py para mayor orden
    CONTRASENA_ADMIN = "admin123"
    
    print("\n==========================================")
    print("       ACCESO DE ADMINISTRADOR")
    print("==========================================")
    clave = input("Ingrese la contraseña: ")

    # Validamos la clave antes de darle acceso a las funciones de modificacion
    if clave != CONTRASENA_ADMIN:
        print("Acceso denegado: Contraseña incorrecta.")
        return

    # Ciclo infinito para que el administrador pueda hacer varios cambios seguidos hasta que decida salir
    while True:
