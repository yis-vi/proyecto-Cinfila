# Cinfila: autoservicio por consola

Proyecto final del curso **Programación de Computadores**.

Cinfila simula un autoservicio de cine por consola, programado en Python. En una sola interacción el usuario elige la película, selecciona sus asientos, agrega combos de confitería y recibe su comprobante, sin pasar por dos filas distintas. Si es estudiante de la Universidad Nacional de Colombia, se le aplica un descuento sobre el total de la compra.

## Integrantes

- Samuel Gabriel Medina Arciniegas
- Karen Sofia Maya Santander
- Yised Viviana Bellaizan Valencia
- Mateo Ruiz Palencia

## Funcionalidades

- Menú interactivo y cartelera de películas (2D, 3D y 4D).
- Salas representadas con matrices: sillas libres (`L`) y ocupadas (`X`).
- Reserva de uno o varios asientos con validación recursiva (sin duplicados ni posiciones fuera de rango).
- Confitería con 5 combos y cantidades.
- Facturación con descuento de estudiante UNAL (10%).
- Comprobante de compra en `.txt` y registro de ventas en `ventas.csv`.
- Modo administrador con contraseña para editar precios, películas y salas.

## Estructura del proyecto

| Archivo | Contenido |
|---|---|
| `main.py` | Punto de entrada del programa; carga los datos guardados y gestiona el menú principal (Cliente, Administrador o Salir) |
| `datos.py` | Datos iniciales: películas, precios de boletas, salas, combos de confitería, descuento UNAL y contraseña del administrador |
| `salas.py` | Creación y visualización de matrices de asientos, reservas y validaciones recursivas de entradas |
| `cliente.py` | Flujo de compra por consola para el cliente (cartelera, selección de sala/asientos, combos, descuento y resumen) |
| `rol_admin.py` | Modo administrador protegido por contraseña (ver estado, modificar precios, gestionar películas/salas y reporte de ventas) |
| `ventas.py` | Cálculo de cobros, descuento UNAL, generación de recibos (`recibo_N.txt`), contador consecutivo, registro en `ventas.csv` y puente con la interfaz |
| `archivos.py` | Persistencia de datos en archivos `.txt` (precios, películas, combos, configuración y estado de asientos de cada sala) |
| `interfaz.py` | Interfaz gráfica del sistema de cine |




