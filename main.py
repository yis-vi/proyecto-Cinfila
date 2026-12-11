from salas import crear_todas_las_salas
from ventas import pedir_opcion_valida
from rol_admin import cargar_cambios, menu_administrador
from cliente import menu_cliente


def main():
    # 1. Carga precios, peliculas y salas modificadas si existe datos_cine.json1
    cargar_cambios()

    # 2. Crea las 5 matrices de asientos ("L") en memoria
    salas_estado = crear_todas_las_salas()

    # 3. Menu principal de roles
    while True:
        print("\n==========================================")
        print("           BIENVENIDO A CINFILA")
        print("==========================================")
        print("1. Modo Cliente (Comprar boletas y combos)")
        print("2. Modo Administrador")
        print("3. Salir")

        opcion = pedir_opcion_valida("Seleccione una opcion: ", [1, 2, 3])

        if opcion == 1:
            menu_cliente(salas_estado)
        elif opcion == 2:
            menu_administrador(salas_estado)
        elif opcion == 3:
            print("Gracias por usar Cinfila. ¡Hasta pronto!")
            break


if __name__ == "__main__":
    main()