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
#mostrar en consola el detalle completo de la compra antes de finalizar
def mostrar_resumen_cliente(id_pelicula, id_sala, asientos, carrito_combos, es_unal, resultado):
    peli = peliculas[id_pelicula]
    # 46 para mantener el mismo estilo del encabezado
    print("\n" + "=" * 46)
    print("           RESUMEN DE TU COMPRA")
    print("=" * 46)
    print(f"Pelicula:         {peli['Titulo']}")
    print(f"Sala:             {id_sala} ({peli['formato']})")
    #", ".join(asientos) une la lista de sillas en un solo texto separado por comas
    print(f"Asientos:         {', '.join(asientos)}")
    print(f"Subtotal boletas: ${resultado['subtotal_boletas']:,}")
    print(f"Subtotal combos:  ${resultado['subtotal_combos']:,}")

    #solo entramos a este bloque si el diccionario carrito_combos no esta vacio
    if carrito_combos:
        print("Combos llevados:")
        for id_c, cant in carrito_combos.items():
            #multiplicamos el precio unitario del combo por la cantidad elegida
            print(f"  - {cant} x {combos[id_c]['nombre']} (${combos[id_c]['precio'] * cant:,})")

    #si es_unal es True, calculamos el porcentaje entero (0.10 * 100 = 10%) y mostramos el ahorro
    if es_unal:
        print(f"Descuento UNAL ({int(descuento_unal * 100)}%): -${resultado['descuento']:,}")
    else:
        print("Descuento UNAL:   No aplicado")

    print("-" * 46)
    print(f"TOTAL A PAGAR:    ${resultado['total']:,}")
    #ruta_recibo viene dentro del diccionario que retorna procesar_compra() en ventas.py
    print(f"Recibo generado:  {resultado['ruta_recibo']}")
    print("=" * 46)

#para coordinar el recorrido desde elegir pelicula hasta comprobante del cliente
def menu_cliente(salas_estado):
    #desempaquetarla pelicula y la sala elegidas
    id_pelicula, id_sala = elegir_pelicula_y_sala(salas_estado)
    #obtener matriz de filas y columnas ("L" y "X") correspondiente a esa sala
    matriz_sala = salas_estado[id_sala]

    #disponibilidad_sala muestra las sillas, valida recursivamente y devuelve la lista de asientos reservados
    asientos = disponibilidad_sala(matriz_sala)
    #si la sala estaba llena o no se reservaron sillas, la lista llega vacia y salimos sin cobrar
    if not asientos:
        print("No se completo la reserva de asientos. Volviendo al menu...")
        return None

    #pedir_combos() pregunta recursivamente si desea combos y retorna un diccionario {id_combo: cantidad}
    carrito_combos = pedir_combos()
    #pedir_si_no() valida que responda 's' o 'n' y devuelve True o False
    es_unal = pedir_si_no("Eres estudiante de la Universidad Nacional de Colombia?")

    #procesar_compra() calcula totales, crea el recibo .txt y guarda la fila en ventas.csv
    resultado = procesar_compra(id_pelicula, asientos, carrito_combos, es_unal)
    mostrar_resumen_cliente(id_pelicula, id_sala, asientos, carrito_combos, es_unal, resultado)

    #si el cliente quiere hacer otra compra, volvemos a ejecutar menu_cliente
    if pedir_si_no("Deseas realizar otra compra?"):
        return menu_cliente(salas_estado)

    return resultado
