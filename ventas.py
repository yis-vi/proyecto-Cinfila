from datos import salas, peliculas, precios_boletas, combos, descuento_unal


#Creacion de salas(matrices)
#Aqui creamos solo una sala, recibe cuantas filas y columnas tiene y devuelve la matriz 
def crear_sala(filas,columnas):
    sala=[]
    for i in range(filas):
        fila=[]
        for i in range(columnas):
            fila.append("L")
        sala.append(fila)
    return sala


#Aqui creamos las 5 salas, recorre el diccionario "salas" de datos.py para obtener los datos de filas y columnas y se los pasa a la funcion "crear_sala"
#para crear cada matriz
def crear_todas_las_salas():
    salas_estado={}
    for numero, datos in salas.items():
        salas_estado[numero]=crear_sala(datos["filas"],datos["columnas"])
    return salas_estado


#mostrar las salas por consola
def mostrar_sala(sala):
    encabezado ="    "

    # mostrar los numeros de las columnas
    for numero in range(1, len(sala[0]) + 1): #se empiezan a contar las columnas desde 1 no 0
        encabezado += f"{numero:3}"  #esto solo lo ponemos para q la sala se muestre ordenada, por eso cada valor se imprime ocupando el mismo espacio q los demas
        #el 3 despues de los dos puntos le dice a python cuando espacios debe ocupar el valor.
    print(encabezado) #solo muestra una linea


    #mostrar las letras de las filas
    for i in range(len(sala)):
        letra= chr(65+i) #en el codigo de caracteres las letras empiezan desde 65, entonces 65="A", 66="B", etc.
        linea= f"{letra}   " #despues de la letra agrego tres espacios en blanco para alinear los asientos a los numeros de las columnas
        for asientos in sala[i]: #recorre todos los asientos de cada fila de la sala correspondiente
            linea += f"{asientos:>3}" # el > obliga a la letra a alinearse a la derecha (para q este parejo a los numeros de las columnas)
        print(linea)#dentro del ciclo pq debe imprimir fila por fila


#funcion para reservar un asiento
def reservar(sala,fila,columna):

    #revisa si la fila o la columna esta en el tamaño establecido de la sala
    if fila<0 or fila>= len(sala) or columna <0 or columna>=len(sala[0]):
        return False

    #revisa si el asiento ya fue vendido
    if sala[fila][columna]=="X":
        return False

    #si pasó ambos filtros, marca el asiento y confirma la reserva
    sala[fila][columna]="X"

    return True


#funcio para convertir el asiento ingresado por el usiario(ejem: B8 o A11) a numero de fila y columna
#devuelve none si el formato no es validp
def convertir_asiento(texto):
    texto=texto.strip().upper() #quita los espacios sobrantes y convierte la letra en mayuscula

    #Debe tener al menos 2 caracteres(1 letra+ 1 número)
    if len(texto)< 2:
        return None

    letra =texto[0]
    numero_texto= texto[1:] #el numero es todo lo qva despues de la primera letra

    #verifica q el primero sea una letra(A-Z) y el resto sean solo dígitos
    #.isalpha pregunta si no es una letra y .isdigit si no es un numero
    if not letra.isalpha() or not numero_texto.isdigit():
        return None

 #ord devuelve el codigo numerico de la letra
    fila =ord(letra)-ord("A")
    columna=int(numero_texto)-1

    return fila, columna



if __name__ == "__main__":
    salas_estado = crear_todas_las_salas()
    sala = salas_estado[1]

    # Pruebas de conversión
    print(convertir_asiento("A1"))     # (0, 0)
    print(convertir_asiento("b5"))     # (1, 4) - funciona en minúscula
    print(convertir_asiento("J22"))    # (9, 21)
    print(convertir_asiento("5B"))     # None - formato al revés
    print(convertir_asiento("B"))      # None - falta el número
    print(convertir_asiento(""))       # None - vacío

    # Prueba combinada: convertir + reservar
    asiento = input("Escribe un asiento para reservar (ej. B5): ")
    coords = convertir_asiento(asiento)
    if coords is None:
        print("Formato inválido.")
    else:
        fila, columna = coords
        if reservar(sala, fila, columna):
            print(f"Asiento {asiento.upper()} reservado con éxito.")
        else:
            print("Ese asiento no existe o ya está ocupado.")

    mostrar_sala(sala)