from collections import Counter
from typing import Counter
import csv
from zipfile import Path
import matplotlib.pyplot as plt


ARCHIVO = r"registro_peajes.csv"

TARIFAS = {
    1: 15200,
    2: 17500,
    3: 21900,
}


ESTADOS = {
    "1": "Activo",
    "2": "En ruta",
    "3": "Detenido",
    "4": "Inactivo",
}


def graficos():
    with open(ARCHIVO, "r", encoding="utf-8-sig", newline="") as archivo:
        lector = csv.DictReader(archivo, delimiter=";")
        vehiculos_grafico = []
        cantidades = []

        for fila in lector:
            vehiculos_grafico.append(fila["vehiculo"])
            cantidades.append(
                sum(int(fila[f"peaje_{peaje}"]) for peaje in TARIFAS)
            )

    if not vehiculos_grafico:
        print("No hay datos para generar el gráfico.")
        return

    total = sum(cantidades)
    porcentajes = [
        (cantidad / total * 100) if total else 0 for cantidad in cantidades
    ]

    plt.figure(figsize=(10, 6))
    barras = plt.bar(
        vehiculos_grafico,
        cantidades,
        color="seagreen",
        edgecolor="black",
        linewidth=1,
    )

    for barra, cantidad, porcentaje in zip(barras, cantidades, porcentajes):
        plt.text(
            barra.get_x() + barra.get_width() / 2,
            barra.get_height() + 0.3,
            f"{cantidad} pasos\n({porcentaje:.1f}%)",
            ha="center",
            fontsize=11,
            fontweight="bold",
        )

    plt.title("Distribución de pasos por vehículo", fontsize=16, fontweight="bold", pad=18)
    plt.xlabel("Vehículo", fontsize=12)
    plt.ylabel("Cantidad de pasos", fontsize=12)
    plt.ylim(0, max(cantidades) + 5)
    plt.grid(axis="y", linestyle="--", alpha=0.4)
    plt.gca().spines["top"].set_visible(False)
    plt.gca().spines["right"].set_visible(False)
    plt.tight_layout()
    plt.show()



vehiculos = []




def cargar_datos():
    vehiculos.clear()
    with open(ARCHIVO, "r", encoding="utf-8-sig") as archivo:
        lector = csv.DictReader(archivo, delimiter=";")

        for envio in lector:
            
            pasos = {
                1: int(envio["peaje_1"]),
                2: int(envio["peaje_2"]),
                3: int(envio["peaje_3"]),
            }
            vehiculo = {
                "vehiculo": a_placa(envio["vehiculo"]),   # placa N-0001 ... N-0020
                "pasos": pasos,
                "estado": envio["estado"].strip(),
            }
            calcular_valores(vehiculo)
            vehiculos.append(vehiculo)

def guardar_datos():
    
    with open(ARCHIVO, "w", encoding="utf-8-sig", newline="") as archivo:
        campos = ["vehiculo", "peaje_1", "peaje_2", "peaje_3", "estado"]
        escritor = csv.DictWriter(archivo, fieldnames=campos, delimiter=";")
        escritor.writeheader()

        for v in vehiculos:
            escritor.writerow({
                "vehiculo": v["vehiculo"],
                "peaje_1": v["pasos"][1],
                "peaje_2": v["pasos"][2],
                "peaje_3": v["pasos"][3],
                "estado": v["estado"],
            })

def calcular_valores(vehiculo):
    valores = {}
    total_pasos = 0
    total_valor = 0

    for peaje, tarifa in TARIFAS.items():
        cantidad = vehiculo["pasos"][peaje]
        valores[peaje] = cantidad * tarifa
        total_pasos += cantidad
        total_valor += valores[peaje]

    vehiculo["valores"] = valores
    vehiculo["total_pasos"] = total_pasos
    vehiculo["total_valor"] = total_valor

def a_placa(identificador):
    numero = "".join(c for c in identificador if c.isdigit())
    return f"N-{int(numero):04d}"

def normalizar_placa(texto):
    return texto.strip().upper().replace("-", "").replace(" ", "")

def formato_pesos(valor):
    return "$" + f"{valor:,}".replace(",", ".")

def nombre_estado(codigo):
    return ESTADOS.get(codigo, f"Desconocido ({codigo})")

def buscar_vehiculo(placa):
    buscada = normalizar_placa(placa)
    for v in vehiculos:
        if normalizar_placa(v["vehiculo"]) == buscada:
            return v
    return None

def mostrar_vehiculo(v):
    print(f"\n  Placa    : {v['vehiculo']}")
    print(f"  Estado   : {nombre_estado(v['estado'])}")
    print("  " + "-" * 52)
    print(f"  {'Peaje':<8}{'Tarifa':>12}{'Pasos':>8}{'Valor':>16}")

    for peaje, tarifa in TARIFAS.items():
        print(
            f"  {peaje:<8}{formato_pesos(tarifa):>12}"
            f"{v['pasos'][peaje]:>8}{formato_pesos(v['valores'][peaje]):>16}"
        )

    print("  " + "-" * 52)
    print(f"  {'TOTAL':<8}{'':>12}{v['total_pasos']:>8}{formato_pesos(v['total_valor']):>16}")

def ver_resumen():
    print("\n  ░░░░░░░░ RESUMEN GENERAL ░░░░░░░░")

    total_vehiculos = len(vehiculos)
    pasos_por_peaje = {peaje: 0 for peaje in TARIFAS}
    recaudo_por_peaje = {peaje: 0 for peaje in TARIFAS}
    vehiculos_por_estado = {codigo: 0 for codigo in ESTADOS}
    recaudo_total = 0

    
    for v in vehiculos:
        for peaje in TARIFAS:
            pasos_por_peaje[peaje] += v["pasos"][peaje]
            recaudo_por_peaje[peaje] += v["valores"][peaje]
        recaudo_total += v["total_valor"]
        vehiculos_por_estado[v["estado"]] = vehiculos_por_estado.get(v["estado"], 0) + 1

    print(f"\n  Vehículos registrados: {total_vehiculos}")

    print("\n  Por peaje:")
    for peaje, tarifa in TARIFAS.items():
        print(
            f"    Peaje {peaje} ({formato_pesos(tarifa)}): "
            f"{pasos_por_peaje[peaje]} pasos -> {formato_pesos(recaudo_por_peaje[peaje])}"
        )

    print("\n  Por estado:")
    for codigo, cantidad in vehiculos_por_estado.items():
        print(f"    {nombre_estado(codigo)}: {cantidad} vehículo(s)")

    print(f"\n  RECAUDO TOTAL: {formato_pesos(recaudo_total)}")

    
    if vehiculos:
        mayor = vehiculos[0]
        for v in vehiculos:
            if v["total_valor"] > mayor["total_valor"]:
                mayor = v
        print(f"  Mayor pagador: {mayor['vehiculo']} ({formato_pesos(mayor['total_valor'])})")

def consultar_placa():
    placa = input("\nIngrese la placa del vehículo (ej. N-0001): ").strip().upper()
    v = buscar_vehiculo(placa)

    if v is None:
        print(f"No se encontró ningún vehículo con la placa '{placa}'.")
    else:
        mostrar_vehiculo(v)

def listar_vehiculos():
    print("\n  ░░░░░░░░ LISTADO DE VEHÍCULOS ░░░░░░░░")
    print(f"  {'Placa':<10}{'P1':>5}{'P2':>5}{'P3':>5}{'Pasos':>7}{'Total':>14}  Estado")
    print("  " + "-" * 60)

    for v in vehiculos:
        print(
            f"  {v['vehiculo']:<10}{v['pasos'][1]:>5}{v['pasos'][2]:>5}{v['pasos'][3]:>5}"
            f"{v['total_pasos']:>7}{formato_pesos(v['total_valor']):>14}  {nombre_estado(v['estado'])}"
        )

def registrar_paso():
    placa = input("\nIngrese la placa del vehículo (ej. N-0001): ").strip().upper()
    v = buscar_vehiculo(placa)

    if v is None:
        print(f"No se encontró ningún vehículo con la placa '{placa}'.")
        return

    print("Peajes disponibles:")
    for peaje, tarifa in TARIFAS.items():
        print(f"  {peaje} -> {formato_pesos(tarifa)}")

    try:
        peaje = int(input("Número de peaje: "))
    except ValueError:
        print("Debe ingresar un número.")
        return

    if peaje not in TARIFAS:
        print("Peaje no válido.")
        return

    v["pasos"][peaje] += 1          # contador del peaje
    calcular_valores(v)             # recalcula valores y totales
    guardar_datos()

    print(f"Paso registrado: {v['vehiculo']} por el peaje {peaje} ({formato_pesos(TARIFAS[peaje])}).")
    print(f"Pasos por este peaje: {v['pasos'][peaje]} | Total del vehículo: {formato_pesos(v['total_valor'])}")


#  OPCIONES 
cargar_datos()

while True:
    print("\n  ░░░░░░░░ SISTEMA DE REGISTRO DE PEAJES ░░░░░░░░ ")

    print("1 Ver Resumen")
    print("2 Consultar por Placa")
    print("3 Listar Vehiculos")
    print("4 Registrar Paso por Peaje")
    print("5 Generar graficos")
    print("6 Salir")
    opcion = input("Seleccione una opción: ")

    if opcion == "1":
        ver_resumen()
    elif opcion == "2":
        consultar_placa()
    elif opcion == "3":
        listar_vehiculos()
    elif opcion == "4":
        registrar_paso()
    elif opcion == "5":
        graficos()
    elif opcion == "6":
        print("Vuelva Pronto!")
        break
    else:
        print("La opción no es valida, Intente de nuevo")