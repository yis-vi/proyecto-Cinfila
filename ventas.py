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
    encabezado = "    "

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


salas_estado=crear_todas_las_salas()
salas_estado[1][0][0] = "X"
mostrar_sala(salas_estado[1])
mostrar_sala(salas_estado[5])