# Sistema de Control y Seguimiento de Peajes

Aplicacion de consola desarrollada en Python para gestionar el registro de pasos por peaje, calcular costos operativos y realizar analisis estadisticos sobre una flota de vehiculos a partir de un archivo CSV.

## Estructura del proyecto

- `proyecto_final.py`: Programa principal con la lectura y escritura del CSV, validacion de datos, menu interactivo, calculos estadisticos y generacion de graficos.
- `registro_peajes.csv`: Base de datos con los registros de los vehiculos separados por punto y coma (`;`).
- `README.md`: Documentacion general del proyecto e instrucciones de ejecucion.

## Funcionalidades

1. **Consultar vehiculo por placa:** Busca un vehiculo por su identificador y muestra su categoria, prioridad, horas en ruta, estado actual, detalle de pasos por peaje y valor total a pagar.
2. **Registrar nuevo paso por peaje:** Permite sumar pasos a cualquiera de los 3 peajes de un vehiculo y actualiza automaticamente el archivo `registro_peajes.csv`.
3. **Ver vehiculos en seguimiento:** Filtra y lista unicamente los vehiculos activos que requieren seguimiento operativo.
4. **Ver resumen estadistico general:** Calcula el total de vehiculos, categorias unicas, distribucion porcentual por estado, recaudo por peaje, media y mediana de pasos y gastos, ademas de conclusiones automaticas.
5. **Ver graficos:** Genera dos graficos de barras con `matplotlib` mostrando la cantidad de vehiculos por estado y el recaudo total por peaje.

## Requisitos y ejecucion

1. Contar con Python 3 instalado e instalar la libreria `matplotlib`:
   ```bash
   python -m pip install matplotlib