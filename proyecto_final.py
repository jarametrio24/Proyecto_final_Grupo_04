import csv
import statistics
import matplotlib.pyplot as plt

ARCHIVO = r"registro_peajes.csv"

TARIFAS = {
    1: 15200,
    2: 17500,
    3: 21900,
}

# Estados validos de la flota
ESTADOS_PERMITIDOS = ("Activo", "En ruta", "Detenido", "Inactivo")

ESTADOS = {
    "1": "Activo",
    "2": "En ruta",
    "3": "Detenido",
    "4": "Inactivo",
}

vehiculos = []
categorias_unicas = set()


def a_placa(texto):
    limpio = texto.strip().upper()
    if "-" not in limpio and len(limpio) > 1:
        return f"{limpio[0]}-{limpio[1:]}"
    return limpio


def nombre_estado(codigo):
    return ESTADOS.get(str(codigo).strip(), "Desconocido")


def calcular_valores(v):
    valores = {}
    total_pasos = 0
    total_valor = 0

    for peaje in (1, 2, 3):
        cant = v["pasos"][peaje]
        val = cant * TARIFAS[peaje]
        valores[peaje] = val
        total_pasos += cant
        total_valor += val

    v["valores"] = valores
    v["total_pasos"] = total_pasos
    v["total_valor"] = total_valor


def cargar_datos():
    vehiculos.clear()
    categorias_unicas.clear()

    with open(ARCHIVO, "r", encoding="utf-8-sig") as archivo:
        lector = csv.DictReader(archivo, delimiter=";")

        for envio in lector:
            pasos = {
                1: int(envio["peaje_1"]),
                2: int(envio["peaje_2"]),
                3: int(envio["peaje_3"]),
            }

            categoria = envio["categoria"].strip().capitalize()
            prioridad = envio["prioridad"].strip().title()
            estado_cod = envio["estado"].strip()

            nombre_est = nombre_estado(estado_cod)
            if nombre_est not in ESTADOS_PERMITIDOS:
                print(f"Advertencia: estado no valido en {envio['vehiculo']}")

            horas_ruta = float(envio["horas_ruta"])
            seguimiento = envio["requiere_seguimiento"].strip().lower() == "si"

            categorias_unicas.add(categoria)

            vehiculo = {
                "vehiculo": a_placa(envio["vehiculo"]),
                "pasos": pasos,
                "estado": estado_cod,
                "categoria": categoria,
                "prioridad": prioridad,
                "horas_ruta": horas_ruta,
                "requiere_seguimiento": seguimiento,
            }
            calcular_valores(vehiculo)
            vehiculos.append(vehiculo)


def guardar_datos():
    with open(ARCHIVO, "w", encoding="utf-8-sig", newline="") as archivo:
        campos = [
            "vehiculo",
            "peaje_1",
            "peaje_2",
            "peaje_3",
            "estado",
            "categoria",
            "prioridad",
            "horas_ruta",
            "requiere_seguimiento",
        ]
        escritor = csv.DictWriter(archivo, fieldnames=campos, delimiter=";")
        escritor.writeheader()

        for v in vehiculos:
            escritor.writerow({
                "vehiculo": v["vehiculo"],
                "peaje_1": v["pasos"][1],
                "peaje_2": v["pasos"][2],
                "peaje_3": v["pasos"][3],
                "estado": v["estado"],
                "categoria": v["categoria"],
                "prioridad": v["prioridad"],
                "horas_ruta": v["horas_ruta"],
                "requiere_seguimiento": "Si" if v["requiere_seguimiento"] else "No",
            })


def mostrar_vehiculo(v):
    print("\n--- INFORMACION DEL VEHICULO ---")
    print("Placa / Codigo :", v["vehiculo"])
    print("Categoria      :", v["categoria"])
    print("Prioridad      :", v["prioridad"])
    print("Horas en ruta  :", f"{v['horas_ruta']:.1f} h")
    print("Seguimiento    :", "Si" if v["requiere_seguimiento"] else "No")
    print("Estado actual  :", nombre_estado(v["estado"]))
    print("-" * 35)
    for peaje in (1, 2, 3):
        print(
            f"Peaje {peaje} | Pasos: {v['pasos'][peaje]:>3} | "
            f"Tarifa: ${TARIFAS[peaje]:>7,} | Valor: ${v['valores'][peaje]:>10,}"
        )
    print("-" * 35)
    print("Total pasos    :", v["total_pasos"])
    print("Total a pagar  :", f"${v['total_valor']:,}")


def buscar_vehiculo():
    placa = a_placa(input("\nIngrese placa o codigo (ej. N-0001): "))
    for v in vehiculos:
        if v["vehiculo"] == placa:
            mostrar_vehiculo(v)
            return
    print("Vehiculo no encontrado.")


def registrar_paso():
    placa = a_placa(input("\nIngrese placa del vehiculo (ej. N-0001): "))
    for v in vehiculos:
        if v["vehiculo"] == placa:
            try:
                peaje = int(input("Numero de peaje (1, 2 o 3): "))
                cantidad = int(input("Cantidad de pasos a sumar: "))
                if peaje in (1, 2, 3) and cantidad > 0:
                    v["pasos"][peaje] += cantidad
                    calcular_valores(v)
                    guardar_datos()
                    print("Paso registrado y guardado correctamente.")
                    mostrar_vehiculo(v)
                else:
                    print("Peaje o cantidad no validos.")
            except ValueError:
                print("Debe ingresar valores numericos.")
            return
    print("Vehiculo no encontrado.")


def listar_seguimiento():
    print("\n--- VEHICULOS QUE REQUIEREN SEGUIMIENTO (ACTIVOS) ---")
    encontrados = 0

    for v in vehiculos:
        estado_texto = nombre_estado(v["estado"])
        if v["requiere_seguimiento"] and estado_texto != "Inactivo":
            encontrados += 1
            print(
                f"- {v['vehiculo']} | Cat: {v['categoria']} | "
                f"Prioridad: {v['prioridad']} | Estado: {estado_texto} | "
                f"Horas: {v['horas_ruta']:.1f}h | Total: ${v['total_valor']:,}"
            )

    if encontrados == 0:
        print("No hay vehiculos activos pendientes de seguimiento.")
    else:
        print(f"Total en seguimiento prioritario: {encontrados} vehiculos.")


def ver_resumen():
    total_vehiculos = len(vehiculos)
    if total_vehiculos == 0:
        print("No hay datos cargados.")
        return

    conteo_estados = {nombre: 0 for nombre in ESTADOS_PERMITIDOS}
    pasos_peajes = {1: 0, 2: 0, 3: 0}
    valores_peajes = {1: 0, 2: 0, 3: 0}
    lista_totales_pasos = []
    lista_totales_valor = []

    for v in vehiculos:
        est = nombre_estado(v["estado"])
        if est in conteo_estados:
            conteo_estados[est] += 1

        lista_totales_pasos.append(v["total_pasos"])
        lista_totales_valor.append(v["total_valor"])

        for peaje in (1, 2, 3):
            pasos_peajes[peaje] += v["pasos"][peaje]
            valores_peajes[peaje] += v["valores"][peaje]

    print("\n================ RESUMEN OPERATIVO ================")
    print("Total vehiculos analizados:", total_vehiculos)
    print("Categorias unicas         :", ", ".join(sorted(categorias_unicas)))

    print("\n--- DISTRIBUCION POR ESTADO ---")
    for est, cantidad in conteo_estados.items():
        porcentaje = (cantidad / total_vehiculos) * 100
        print(f"- {est:<10}: {cantidad:>2} vehiculos ({porcentaje:5.1f}%)")

    print("\n--- RECAUDO Y PASOS POR PEAJE ---")
    for peaje in (1, 2, 3):
        print(
            f"Peaje {peaje} | Pasos: {pasos_peajes[peaje]:>4} | "
            f"Recaudo: ${valores_peajes[peaje]:>12,}"
        )

    total_pasos_flota = sum(lista_totales_pasos)
    total_recaudo_flota = sum(lista_totales_valor)

    media_pasos = statistics.mean(lista_totales_pasos)
    mediana_pasos = statistics.median(lista_totales_pasos)
    media_valor = statistics.mean(lista_totales_valor)
    mediana_valor = statistics.median(lista_totales_valor)

    print("\n--- INDICADORES ESTADISTICOS ---")
    print(f"Total pasos flota   : {total_pasos_flota}")
    print(f"Recaudo total flota : ${total_recaudo_flota:,}")
    print(f"Media pasos/veh.    : {media_pasos:.2f} | Mediana: {mediana_pasos:.2f}")
    print(f"Media gasto/veh.    : ${media_valor:,.2f} | Mediana: ${mediana_valor:,.2f}")

    peaje_top = max(valores_peajes, key=valores_peajes.get)
    activos_o_ruta = conteo_estados["Activo"] + conteo_estados["En ruta"]
    pct_operativo = (activos_o_ruta / total_vehiculos) * 100

    print("\n--- CONCLUSIONES OPERATIVAS ---")
    print(
        f"1. El Peaje {peaje_top} concentra el mayor gasto operativo de la flota "
        f"con ${valores_peajes[peaje_top]:,}."
    )
    print(
        f"2. El {pct_operativo:.1f}% de la flota ({activos_o_ruta} de {total_vehiculos} "
        f"vehiculos) se encuentra operativa (Activa o En ruta)."
    )


def graficos():
    if not vehiculos:
        print("No hay datos para graficar.")
        return

    conteo_estados = {nombre: 0 for nombre in ESTADOS_PERMITIDOS}
    valores_peajes = [0, 0, 0]

    for v in vehiculos:
        est = nombre_estado(v["estado"])
        if est in conteo_estados:
            conteo_estados[est] += 1
        valores_peajes[0] += v["valores"][1]
        valores_peajes[1] += v["valores"][2]
        valores_peajes[2] += v["valores"][3]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))

    ax1.bar(conteo_estados.keys(), conteo_estados.values(), color=["#2ecc71", "#3498db", "#f39c12", "#e74c3c"])
    ax1.set_title("Vehiculos por Estado")
    ax1.set_xlabel("Estado")
    ax1.set_ylabel("Cantidad de vehiculos")

    ax2.bar(["Peaje 1", "Peaje 2", "Peaje 3"], valores_peajes, color=["#1abc9c", "#9b59b6", "#34495e"])
    ax2.set_title("Recaudo Total por Peaje ($)")
    ax2.set_xlabel("Peaje")
    ax2.set_ylabel("Pesos (COP)")

    plt.tight_layout()
    plt.show()


def menu():
    cargar_datos()
    while True:
        print("\n=== SISTEMA DE CONTROL DE PEAJES ===")
        print("1. Consultar vehiculo por placa")
        print("2. Registrar nuevo paso por peaje")
        print("3. Ver vehiculos en seguimiento")
        print("4. Ver resumen estadistico general")
        print("5. Ver graficos")
        print("6. Salir")

        opcion = input("Seleccione una opcion: ").strip()

        if opcion == "1":
            buscar_vehiculo()
        elif opcion == "2":
            registrar_paso()
        elif opcion == "3":
            listar_seguimiento()
        elif opcion == "4":
            ver_resumen()
        elif opcion == "5":
            graficos()
        elif opcion == "6":
            print("Saliendo del sistema...")
            break
        else:
            print("Opcion no valida. Intente nuevamente.")


if __name__ == "__main__":
    menu()