import csv

with open(r"registro_peajes.csv", "r", encoding="utf-8-sig") as archivo:
    lector = csv.DictReader(archivo, delimiter=";")

    for envio in lector:
        print(
            envio["vehiculo"],
            envio["peaje_1"],
            envio["peaje_2"],
            envio["peaje_3"],
            envio["estado"]
        )
