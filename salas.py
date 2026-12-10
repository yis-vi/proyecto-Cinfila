from datos import salas, peliculas, precios_boletas, combos, descuento_unal


#Creacion de salas(matrices)
#Aqui creamos solo una sala, recibe cuantas filas y columnas tiene y devuelve la matriz 
def crear_sala(filas,columnas):
    sala=[]
    for i in range(filas):
        fila=[]
        for j in range(columnas):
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
    #.isalpha pregunta si es una letra y .isdigit si es un numero
    if not letra.isalpha() or not numero_texto.isdigit():
        return None

 #ord devuelve el codigo numerico de la letra
    fila =ord(letra)-ord("A")
    columna=int(numero_texto)-1

    return fila, columna

#funcion para contar lo asientos libres
def contar_asientos_libres(sala):
    libres=0
    for fila in sala:
        for asiento in fila:
            if asiento == "L":
                libres+=1
    return libres

#aqui creo una funcion recursiva para validar que la respuesta del cliente si sea lo que se pide, en este caso
#con numeros. Si la respuesta es invalida, vuelve a preguntar de manera automatica hasta q el usuario ingrese una respuesta
#valida
def pedir_entero_positivo(mensaje):  #el mesaje corresponde a la preunta q se le realiza al usuario
    entrada= input(mensaje).strip()
    if entrada.isdigit() and int(entrada) > 0: #aqui se valida que si sea un numero positivo
        return int(entrada) #retorna la respuesta valida
    print("Entrada inválida. Por favor escribe un número mayor a 0.")
    return pedir_entero_positivo(mensaje) #vuelve a correr la funcion si la respuesta fue invalida


#esta junto a la funcion "contar_asientos_libres" garantizan que el cliente no compre mas boletas de las q quedan libres en la sala
def pedir_cantidad(libres):
    cantidad= pedir_entero_positivo(f"¿Cuántas boletas deseas comprar? (máximo {libres}): ")
    if cantidad>libres:
        print(f"Solo quedan {libres} asientos libres.")
        return pedir_cantidad(libres)
    return cantidad


#funcion para pedir el asiento y marcarlo como vendido si se valida correctamente
def pedir_asiento(sala):
    entrada= input("Ingresa el asiento que deseas (ej. B5): ").strip().upper()
    asiento=convertir_asiento(entrada) #retorna la fila y la columna si la entrada es correcta, de lo contrario guarda "none"

    if asiento is None: #si no es correcto vuelve a correr la funcion y le pregunta de nuevo
        print("Formato inválido. Usa una letra seguida de un número (ej. B5).")
        return pedir_asiento(sala)

    fila,columna = asiento
    #esto es para validar q no ese asiento no este vendido
    if not reservar(sala, fila,columna):
        print(f"El asiento {entrada} no existe o ya está ocupado. Intenta otro.")
        return pedir_asiento(sala)

    print(f"Asiento {entrada} reservado con éxito.")
    return entrada


#funcion para mostrar la disponibilidad de asiento de una sala
def disponibilidad_sala(sala):
    libres= contar_asientos_libres(sala)
    if libres == 0:
        print("Esta sala esta llena.")
        return []

    mostrar_sala(sala)
    cantidad =pedir_cantidad(libres)
    asientos_comprados= []

    for i in range(cantidad):
        print(f"\n--- Seleccion de asiento {i+1} de {cantidad} ---")
        asiento=pedir_asiento(sala)
        asientos_comprados.append(asiento)

    mostrar_sala(sala)

    return asientos_comprados
