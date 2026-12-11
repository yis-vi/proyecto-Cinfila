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
