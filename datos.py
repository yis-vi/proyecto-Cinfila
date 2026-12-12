#datos iniciales:
precios_boletas={"2D": 22000, "3D": 25000, "4D": 45000}
peliculas={
    1:{"Titulo": "Epstein y Medina: la relacion que cambio el rumbo del mundo", "duracion": 134, "clasificacion": +18, "formato": "2D", "sala": 1},
    2:{"Titulo": "Elon Medina: el genio detras del imperio", "duracion": 150,"clasificacion": +15, "formato": "2D", "sala": 2},
    3:{"Titulo": "Diario de una pasion de Medina", "duracion": 120,"clasificacion": +18, "formato": "3D", "sala": 3},
    4:{"Titulo": "Como entrenar a tu Medina 2", "duracion": 200,"clasificacion": +12, "formato": "3D", "sala": 4},
    5:{"Titulo": "La bella y Medina", "duracion": 185,"clasificacion": +7, "formato": "4D", "sala": 5}
}

salas={
    1:{"tipo": "2D convencional","filas":10, "columnas": 22},
    2:{"tipo": "2D convencional","filas":10, "columnas": 22},
    3:{"tipo": "3D convencional","filas":10, "columnas": 25},
    4:{"tipo": "3D convencional","filas":10, "columnas": 25},
    5:{"tipo": "DINAMAX 4D","filas":10, "columnas": 21},
}

combos={
    1:{"nombre": "Combo Cine Fan", "incluye": "Crispeta de sal - Gaseosa mediana", "precio": 24900},
    2:{"nombre": "Combo Cine Pro", "incluye": "Crispeta - Gaseosa - Perro caliente", "precio": 39900},
    3:{"nombre": "Combo Cine Fan para dos", "incluye": "Crispeta grande - Dos gaseosas", "precio": 43900},
    4:{"nombre": "Combo Cine Pro para dos", "incluye": "Crispeta - Dos gaseosas - Dos perros calientes", "precio": 62900},
    5:{"nombre": "Combo Cine Fan Junior", "incluye": "Crispeta pequeña - Gaseosa pequeña", "precio": 19900},
}

descuento_unal= 0.10

#contraseña del rol de admin 
CONTRASENA_ADMIN = "admin123"

