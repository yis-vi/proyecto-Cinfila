import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "Codigo_fuente"))

from archivos import cargar_todo
from ventas import pedir_opcion_valida
from rol_admin import menu_administrador
from cliente import menu_cliente


def main():
    salas_estado = cargar_todo()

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
