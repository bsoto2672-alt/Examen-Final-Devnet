from getpass import getpass
from datetime import datetime
import requests

BASE_URL = "https://graphhopper.com/api/1"


def pedir(mensaje):
    valor = input(mensaje).strip()

    if valor.lower() == "v":
        raise SystemExit("Programa finalizado.")

    return valor


def consultar(endpoint, parametros, clave):
    parametros["key"] = clave

    respuesta = requests.get(
        BASE_URL + endpoint,
        params=parametros,
        timeout=30
    )

    datos = respuesta.json()

    if respuesta.status_code != 200:
        mensaje = datos.get("message", "Consulta rechazada.")
        raise ValueError(str(mensaje).replace(clave, "[oculta]"))

    return datos


def buscar_ciudad(ciudad, clave):
    datos = consultar(
        "/geocode",
        {
            "q": ciudad,
            "limit": 5,
            "locale": "es"
        },
        clave
    )

    lugares = datos.get("hits", [])

    if not lugares:
        raise ValueError("No se encontro la ciudad: " + ciudad)

    print("\nRESULTADOS PARA:", ciudad)

    for numero, lugar in enumerate(lugares, 1):
        nombre = lugar.get("name", "")
        localidad = lugar.get("city", "")
        estado = lugar.get("state", "")
        pais = lugar.get("country", "")
        tipo = lugar.get("osm_value", "")
        punto = lugar["point"]

        print(f"\n{numero}. {nombre}")
        print(f"   Localidad: {localidad}")
        print(f"   Region o provincia: {estado}")
        print(f"   Pais: {pais} | Tipo: {tipo}")
        print(f"   Coordenadas: {punto['lat']}, {punto['lng']}")

    while True:
        opcion = pedir("\nSeleccione el numero de la ciudad: ")

        if opcion.isdigit() and 1 <= int(opcion) <= len(lugares):
            lugar = lugares[int(opcion) - 1]
            punto = lugar["point"]

            partes = [
                lugar.get("name"),
                lugar.get("city"),
                lugar.get("state"),
                lugar.get("country")
            ]

            etiqueta = ", ".join(
                dict.fromkeys(parte for parte in partes if parte)
            )

            print("Lugar seleccionado:", etiqueta)

            coordenadas = f"{punto['lat']},{punto['lng']}"
            return coordenadas, etiqueta

        print("Seleccione un numero de la lista o v para salir.")


def main():
    print("CONSULTA DE RUTAS - EXAMEN DEVNET")
    print("Escriba v en cualquier pregunta para salir.")

    clave = getpass("Ingrese su clave de GraphHopper: ").strip()

    if clave.lower() == "v":
        print("Programa finalizado.")
        return

    if not clave:
        print("La clave no puede estar vacia.")
        return

    transportes = {
        "1": ("car", "Automovil"),
        "2": ("bike", "Bicicleta"),
        "3": ("foot", "A pie")
    }

    while True:
        print("\nNUEVA CONSULTA")

        origen = pedir("Ciudad de Origen (incluya pais): ")
        destino = pedir("Ciudad de Destino (incluya pais): ")

        if not origen or not destino:
            print("Debe ingresar ambas ciudades.")
            continue

        print("\nMEDIOS DE TRANSPORTE")
        print("1. Automovil")
        print("2. Bicicleta")
        print("3. A pie")

        opcion = pedir("Seleccione el medio de transporte: ")

        if opcion not in transportes:
            print("Opcion no valida.")
            continue

        perfil, transporte = transportes[opcion]

        try:
            punto_origen, nombre_origen = buscar_ciudad(
                origen, clave
            )

            punto_destino, nombre_destino = buscar_ciudad(
                destino, clave
            )

            datos = consultar(
                "/route",
                {
                    "point": [punto_origen, punto_destino],
                    "profile": perfil,
                    "locale": "es",
                    "instructions": "true"
                },
                clave
            )

            if not datos.get("paths"):
                print("No se encontro una ruta para ese transporte.")
                continue

            ruta = datos["paths"][0]

            kilometros = ruta["distance"] / 1000
            millas = ruta["distance"] / 1609.344

            segundos_totales = round(ruta["time"] / 1000)
            horas, resto = divmod(segundos_totales, 3600)
            minutos, segundos = divmod(resto, 60)

            fecha = datetime.now().astimezone().isoformat(
                timespec="seconds"
            )

            print("\nRESUMEN DEL VIAJE")
            print("Fecha y hora:", fecha)
            print("Origen seleccionado:", nombre_origen)
            print("Destino seleccionado:", nombre_destino)
            print("Transporte:", transporte)
            print(f"Distancia: {kilometros:.2f} kilometros")
            print(f"Distancia: {millas:.2f} millas")
            print(
                f"Duracion: {horas} h "
                f"{minutos} min {segundos} s"
            )

            pedir("\nPresione Enter para ver la narrativa: ")

            print("\nNARRATIVA DEL VIAJE")
            print("Fecha y hora:", fecha)

            instrucciones = ruta.get("instructions", [])

            for numero, paso in enumerate(instrucciones, 1):
                distancia = paso["distance"] / 1000
                print(
                    f"{numero}. {paso['text']} "
                    f"({distancia:.2f} km)"
                )

                if numero % 10 == 0 and numero < len(instrucciones):
                    pedir("\nPresione Enter para continuar: ")
                    print("\nNARRATIVA DEL VIAJE - CONTINUACION")
                    print("Fecha y hora:", fecha)

            autores = datos.get("info", {}).get("copyrights", [])
            print("\nDatos:", ", ".join(autores))

        except requests.exceptions.RequestException:
            print("Error de conexion. Revise el acceso a Internet.")

        except ValueError as error:
            print("Error:", str(error).replace(clave, "[oculta]"))

        except (KeyError, IndexError, TypeError):
            print("La API devolvio una respuesta inesperada.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nPrograma finalizado.")
