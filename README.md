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
| `datos.py` | Datos iniciales: películas, precios, salas, combos, descuento y contraseña del administrador |
| `salas.py` | Matrices de asientos, reservas y validaciones recursivas |
| `administrador.py` | Modo administrador (precios, películas y salas) |
| `ventas.py` | Cobro de boletas y combos, descuento UNAL, recibo `.txt` y puente con la interfaz gráfica |

## Avances

| Fecha | Parte | Responsable | Avance |
|---|---|---|---|
| 10/12/2026 | `ventas.py` (Opción C) | Mateo Ruiz Palencia | Cálculo del cobro de boletas y combos, descuento UNAL, recibo `.txt`, registro en `ventas.csv`, función `procesar_compra()` para la interfaz y flujo de compra por consola |
| _por completar | `datos.py` y `salas.py` (Opción A) | Viviana Bellaizan Valencia | Datos iniciales, matrices de salas, reservas y validaciones recursivas |
| _por completar_ | Modo administrador (Opción B) | Karen Maya | Funciones para ver el estado del cine y modificar precios, películas y salas. Falta el ciclo del menú, la persistencia en archivos y el reinicio de asientos |
| _por completar_ | Interfaz gráfica | Samuel Gabriel Medina Arciniegas | Conexión de los botones con `procesar_compra()` |

## Pendiente

- Ciclo del menú del administrador.
- Guardado de cambios del administrador en archivos.
- Menú principal (`main.py`) que una los roles Cliente y Administrador.
- Reportes de ventas a partir de `ventas.csv`.

## Cómo usar `procesar_compra()`

```python
from ventas import procesar_compra

resultado = procesar_compra(id_pelicula, asientos, carrito_combos, es_unal)
# id_pelicula: 1 a 5 | asientos: ["B5", "B6"] | carrito_combos: {1: 2} o {} | es_unal: True/False
# devuelve: subtotal_boletas, subtotal_combos, subtotal, descuento, total, ruta_recibo
```
