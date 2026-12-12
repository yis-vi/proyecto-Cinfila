# rol_cliente.py - Flujo de compra por consola para el cliente

from datos import peliculas, salas, combos, precios_boletas, descuento_unal
from salas import disponibilidad_sala, pedir_opcion_valida, pedir_si_no
from ventas import pedir_combos, procesar_compra
from archivos import guardar_sala


def mostrar_cartelera():
    print("\n" + "=" * 46)
    print("              CARTELERA CINFILA")
    print("=" * 46)
    for id_p, info in peliculas.items():
        formato = info["formato"]
        precio = precios_boletas.get(formato, 0)
        print(f"{id_p}. {info['Titulo']}")
        print(f"   Duracion: {info['duracion']} min | Clasificacion: +{info['clasificacion']}")
        print(f"   Formato: {formato} | Sala asignada: {info['sala']} | Boleta: ${precio:,}")
        print("-" * 46)


def elegir_pelicula_y_sala(salas_estado):
    mostrar_cartelera()
    id_pelicula = pedir_opcion_valida("Selecciona el numero de la pelicula: ", list(peliculas.keys()))
    info_peli = peliculas[id_pelicula]
    id_sala = info_peli["sala"]

    if id_sala not in salas_estado:
        print(f"La sala {id_sala} no esta disponible en este momento.")
        id_sala = pedir_opcion_valida("Elige otra sala disponible: ", list(salas_estado.keys()))

    print(f"\nHas elegido '{info_peli['Titulo']}' en la Sala {id_sala} ({salas[id_sala]['tipo']}).")
    return id_pelicula, id_sala


def mostrar_resumen_cliente(id_pelicula, id_sala, asientos, carrito_combos, es_unal, resultado):
    peli = peliculas[id_pelicula]
    print("\n" + "=" * 46)
    print("           RESUMEN DE TU COMPRA")
    print("=" * 46)
    print(f"Pelicula:         {peli['Titulo']}")
    print(f"Sala:             {id_sala} ({peli['formato']})")
    print(f"Asientos:         {', '.join(asientos)}")
    print(f"Subtotal boletas: ${resultado['subtotal_boletas']:,}")
    print(f"Subtotal combos:  ${resultado['subtotal_combos']:,}")

    if carrito_combos:
        print("Combos llevados:")
        for id_c, cant in carrito_combos.items():
            print(f"  - {cant} x {combos[id_c]['nombre']} (${combos[id_c]['precio'] * cant:,})")

    if es_unal:
        print(f"Descuento UNAL ({int(descuento_unal * 100)}%): -${resultado['descuento']:,}")
    else:
        print("Descuento UNAL:   No aplicado")

    print("-" * 46)
    print(f"TOTAL A PAGAR:    ${resultado['total']:,}")
    print(f"Recibo generado:  {resultado['ruta_recibo']}")
    print("=" * 46)


def menu_cliente(salas_estado):
    id_pelicula, id_sala = elegir_pelicula_y_sala(salas_estado)
    matriz_sala = salas_estado[id_sala]

    asientos = disponibilidad_sala(matriz_sala)
    if not asientos:
        print("No se completo la reserva de asientos. Volviendo al menu...")
        return None

    carrito_combos = pedir_combos()
    es_unal = pedir_si_no("Eres estudiante de la Universidad Nacional de Colombia?")

    resultado = procesar_compra(id_pelicula, asientos, carrito_combos, es_unal)
    guardar_sala(matriz_sala, id_sala)
    mostrar_resumen_cliente(id_pelicula, id_sala, asientos, carrito_combos, es_unal, resultado)

    if pedir_si_no("Deseas realizar otra compra?"):
        return menu_cliente(salas_estado)

    return resultado
