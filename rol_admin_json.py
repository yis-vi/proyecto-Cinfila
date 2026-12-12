#importar modulos del sistema para archivos y formato json
import os
import json
#importar diccionarios iniciales y contraseña desde datos.py
from datos import precios_boletas, peliculas, salas, combos, CONTRASENA_ADMIN
#importar funcion para construir matrices de asientos libres desde salas.py
from salas import crear_sala
#importar validaciones recursivas de entradas numericas desde ventas.py
from ventas import pedir_opcion_valida, pedir_entero_positivo

ARCHIVO_DATOS = "datos_cine.json"

#guardar diccionarios actualizados en archivo json para conservar cambios
def guardar_cambios():
    #convertir claves enteras a texto porque json exige claves tipo string
    estado = {
        "precios_boletas": precios_boletas,
        "peliculas": {str(k): v for k, v in peliculas.items()},
        "salas": {str(k): v for k, v in salas.items()},
        "combos": {str(k): v for k, v in combos.items()},
    }
    #escribir diccionario completo en disco con codificacion utf-8
    with open(ARCHIVO_DATOS, "w", encoding="utf-8") as f:
        json.dump(estado, f, indent=4, ensure_ascii=False)


#cargar configuracion guardada desde json si el archivo existe
def cargar_cambios():
    #detener ejecucion si aun no se ha guardado ningun cambio previo
    if not os.path.exists(ARCHIVO_DATOS):
        return
    #leer contenido del archivo json en memoria
    with open(ARCHIVO_DATOS, "r", encoding="utf-8") as f:
        estado = json.load(f)
    #actualizar precios de boletas manteniendo la misma referencia del diccionario
    precios_boletas.clear()
    precios_boletas.update(estado["precios_boletas"])
    #reconstruir diccionario de peliculas convirtiendo claves de nuevo a enteros
    peliculas.clear()
    for k, v in estado["peliculas"].items():
        peliculas[int(k)] = v
    #reconstruir diccionario de salas convirtiendo claves de nuevo a enteros
    salas.clear()
    for k, v in estado["salas"].items():
        salas[int(k)] = v
    #reconstruir diccionario de combos convirtiendo claves de nuevo a enteros
    combos.clear()
    for k, v in estado["combos"].items():
        combos[int(k)] = v


#reiniciar todos los asientos de una sala a estado libre ("L")
def reiniciar_sala(salas_estado, id_sala):
    #verificar que exista diccionario de estados y que la sala este registrada
    if salas_estado is not None and id_sala in salas_estado:
        #obtener dimensiones configuradas de filas y columnas para esa sala
        filas = salas[id_sala]["filas"]
        columnas = salas[id_sala]["columnas"]
        #reemplazar matriz actual por una matriz limpia llena de "L"
        salas_estado[id_sala] = crear_sala(filas, columnas)


#mostrar precios, cartelera, salas y combos vigentes en consola
def ver_informacion_actual():
    print("\n--- ESTADO ACTUAL DEL CINE ---")
    print("\n[Precios de Boletas]")
    #recorrer formatos y precios para imprimirlos con separador de miles
    for formato, precio in precios_boletas.items():
        print(f"  - Formato {formato}: ${precio:,}")
    print("\n[Peliculas en Cartelera]")
    #listar cada pelicula con duracion, clasificacion, formato y sala
    for id_p, info in peliculas.items():
        print(f"  {id_p}. {info['Titulo']} | Duracion: {info['duracion']} min | +{info['clasificacion']} | Formato: {info['formato']} | Sala: {info['sala']}")
    print("\n[Salas Configuradas]")
    #mostrar tipo de tecnologia y dimensiones de cada sala
    for id_s, info in salas.items():
        print(f"  Sala {id_s}: {info['tipo']} ({info['filas']} filas x {info['columnas']} columnas)")
    print("\n[Combos de Confiteria]")
    #listar combos disponibles junto con descripcion y precio
    for id_c, info in combos.items():
        print(f"  {id_c}. {info['nombre']} ({info['incluye']}) -> ${info['precio']:,}")


#modificar precios de boletas o combos y persistir cambios en json
def modificar_precios():
    print("\n--- MODIFICAR PRECIOS ---")
    print("1. Precio de boletas (2D, 3D, 4D)")
    print("2. Precio de combos de confiteria")
    #validar que el usuario seleccione exclusivamente opcion 1 o 2
    sub_opcion = pedir_opcion_valida("Seleccione una opcion: ", [1, 2])
    if sub_opcion == 1:
        #mostrar tarifas actuales antes de solicitar el formato a editar
        for formato, precio in precios_boletas.items():
            print(f"Formato {formato}: ${precio:,}")
        formato_elegido = input("Escriba el formato a modificar (2D, 3D o 4D): ").strip().upper()
        #comprobar existencia del formato dentro de precios_boletas
        if formato_elegido in precios_boletas:
            nuevo_precio = pedir_entero_positivo(f"Ingrese el nuevo precio para {formato_elegido}: ")
            precios_boletas[formato_elegido] = nuevo_precio
            #guardar cambio inmediatamente en archivo json
            guardar_cambios()
            print(f"Nuevo precio de {formato_elegido}: ${precios_boletas[formato_elegido]:,}")
        else:
            print("Error: Ese formato no existe.")
    elif sub_opcion == 2:
        #mostrar combos actuales con su identificador para elegir cual actualizar
        for id_c, datos_c in combos.items():
            print(f"{id_c}. {datos_c['nombre']} - Actual: ${datos_c['precio']:,}")
        id_combo = pedir_opcion_valida("Ingrese el ID del combo a modificar: ", list(combos.keys()))
        nuevo_precio = pedir_entero_positivo(f"Ingrese el nuevo precio para '{combos[id_combo]['nombre']}': ")
        #actualizar unicamente el campo precio dentro del combo elegido
        combos[id_combo]["precio"] = nuevo_precio
        #guardar cambio inmediatamente en archivo json
        guardar_cambios()
        print("Precio del combo actualizado con exito.")


#gestionar cartelera editando una pelicula existente o agregando una nueva
def gestionar_peliculas(salas_estado=None):
    print("\n--- GESTION DE PELICULAS ---")
    for id_p, datos_p in peliculas.items():
        print(f"{id_p}. {datos_p['Titulo']} (Formato: {datos_p['formato']} | Sala: {datos_p['sala']})")
    print("\n1. Cambiar datos de una pelicula existente")
    print("2. Agregar una pelicula nueva")
    accion = pedir_opcion_valida("Seleccione una opcion: ", [1, 2])
    if accion == 1:
        id_p = pedir_opcion_valida("Ingrese el ID de la pelicula a cambiar: ", list(peliculas.keys()))
        #conservar numero de sala anterior por si cambia de sala y requiere limpieza
        sala_anterior = peliculas[id_p]["sala"]
        nuevo_titulo = input("Nuevo titulo de la pelicula: ").strip()
        nueva_duracion = pedir_entero_positivo("Duracion en minutos: ")
        nueva_clasif = pedir_entero_positivo("Clasificacion de edad (ej. 7, 12, 15, 18): ")
        nuevo_formato = input("Formato (2D, 3D, 4D): ").strip().upper()
        #validar que el formato exista en precios_boletas antes de guardar
        if nuevo_formato not in precios_boletas:
            print("Error: Formato no valido.")
            return
        nueva_sala = pedir_opcion_valida("Numero de sala asignada: ", list(salas.keys()))
        #reemplazar diccionario completo de la pelicula seleccionada
        peliculas[id_p] = {
            "Titulo": nuevo_titulo,
            "duracion": nueva_duracion,
            "clasificacion": nueva_clasif,
            "formato": nuevo_formato,
            "sala": nueva_sala,
        }
        #reiniciar asientos de sala anterior y nueva para evitar sillas ocupadas viejas
        reiniciar_sala(salas_estado, sala_anterior)
        reiniciar_sala(salas_estado, nueva_sala)
        guardar_cambios()
        print(f"Pelicula #{id_p} actualizada con exito.")
    elif accion == 2:
        #calcular siguiente id disponible sumando 1 al mayor id existente
        nuevo_id = max(peliculas.keys()) + 1 if peliculas else 1
        titulo = input("Titulo de la nueva pelicula: ").strip()
        duracion = pedir_entero_positivo("Duracion en minutos: ")
        clasif = pedir_entero_positivo("Clasificacion de edad (ej. 7, 12, 15, 18): ")
        formato = input("Formato (2D, 3D, 4D): ").strip().upper()
        if formato not in precios_boletas:
            print("Error: Formato no valido.")
            return
        sala = pedir_opcion_valida("Numero de sala asignada: ", list(salas.keys()))
        #insertar nueva pelicula en el diccionario principal
        peliculas[nuevo_id] = {
            "Titulo": titulo,
            "duracion": duracion,
            "clasificacion": clasif,
            "formato": formato,
            "sala": sala,
        }
        #dejar libre la sala asignada a la nueva pelicula
        reiniciar_sala(salas_estado, sala)
        guardar_cambios()
        print(f"Pelicula '{titulo}' agregada con exito.")


#gestionar asignacion de salas, tipo de tecnologia o reinicio de asientos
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
        #reiniciar sillas en sala anterior y sala nueva tras mover la pelicula
        reiniciar_sala(salas_estado, sala_anterior)
        reiniciar_sala(salas_estado, nueva_sala)
        guardar_cambios()
        print(f"Ahora '{peliculas[id_p]['Titulo']}' se proyectara en la Sala {nueva_sala}.")
    elif accion == 2:
        for id_s, datos_s in salas.items():
            print(f"Sala {id_s}: {datos_s['tipo']} ({datos_s['filas']}x{datos_s['columnas']})")
        id_s = pedir_opcion_valida("Ingrese el numero de sala a modificar: ", list(salas.keys()))
        nuevo_tipo = input("Ingrese el nuevo tipo (ej. 2D convencional, 3D convencional, DINAMAX 4D): ").strip()
        salas[id_s]["tipo"] = nuevo_tipo
        guardar_cambios()
        print(f"Sala {id_s} actualizada a '{nuevo_tipo}'.")
    elif accion == 3:
        id_s = pedir_opcion_valida("Ingrese el numero de sala a reiniciar: ", list(salas.keys()))
        #limpiar matriz de asientos de la sala elegida sin alterar peliculas
        reiniciar_sala(salas_estado, id_s)
        print(f"Asientos de la Sala {id_s} reiniciados a libres ('L').")


#validar clave de acceso y ejecutar ciclo principal del menu administrador
def menu_administrador(salas_estado=None):
    print("\n==========================================")
    print("       ACCESO DE ADMINISTRADOR")
    print("==========================================")
    clave = input("Ingrese la contraseña: ")
    #denegar acceso si la contraseña no coincide con CONTRASENA_ADMIN
    if clave != CONTRASENA_ADMIN:
        print("Acceso denegado: Contraseña incorrecta.")
        return
    #mantener activo el menu para realizar multiples operaciones hasta salir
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