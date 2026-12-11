from datos import peliculas, salas, combos, precios_boletas, descuento_unal
from salas import disponibilidad_sala
from ventas import (
    pedir_opcion_valida,
    pedir_si_no,
    pedir_combos,
    procesar_compra,
)
#muestra todas las peliculas disponibles con sus detalles y precio por formato
def mostrar_cartelera():
    # ("\n" + "=" * 46) es para dibujar una linea divisoria de 46 caracteres de ancho
    print("\n" + "=" * 46)
    print("              CARTELERA CINFILA")
    print("=" * 46)
    #.items() entrega al tiempo la clave (id_p) y el diccionario interno (info) de cada pelicula
    for id_p, info in peliculas.items():
        formato = info["formato"]
        #.get(formato, 0) busca el precio del formato y devuelve 0 si no existe
        precio = precios_boletas.get(formato, 0)
        print(f"{id_p}. {info['Titulo']}")
        print(f"   Duracion: {info['duracion']} min | Clasificacion: +{info['clasificacion']}")
        #:, agrega separadores de miles al precio
        print(f"   Formato: {formato} | Sala asignada: {info['sala']} | Boleta: ${precio:,}")
        #dibujamos una linea de guiones de 46 caracteres para separar cada pelicula visualmente
        print("-" * 46)

#permite al cliente elegir una pelicula de la cartelera y verifica su sala asignada
def elegir_pelicula_y_sala(salas_estado):
    mostrar_cartelera()
    #list(peliculas.keys()) convierte los ids en una lista de opciones validas
    id_pelicula = pedir_opcion_valida("Selecciona el numero de la pelicula: ", list(peliculas.keys()))
    info_peli = peliculas[id_pelicula]
    id_sala = info_peli["sala"]

    #si el administrador cambio una sala y ese numero ya no existe en salas_estado, pedimos una valida
    if id_sala not in salas_estado:
        print(f"La sala {id_sala} no esta disponible en este momento.")
        id_sala = pedir_opcion_valida("Elige otra sala disponible: ", list(salas_estado.keys()))

    print(f"\nHas elegido '{info_peli['Titulo']}' en la Sala {id_sala} ({salas[id_sala]['tipo']}).")
    #retornamos dos valores para usarlos en el flujo principal de compra
    return id_pelicula, id_sala
