from datetime import datetime
from getpass import getpass
from xml.dom.minidom import parseString

from ncclient import manager


CONFIGURACION = """
<config xmlns="urn:ietf:params:xml:ns:netconf:base:1.0">
  <native xmlns="http://cisco.com/ns/yang/Cisco-IOS-XE-native">
    <hostname>Braulio-Soto</hostname>
    <interface>
      <Loopback>
        <name>11</name>
        <description>Loopback del examen Devnet</description>
        <ip>
          <address>
            <primary>
              <address>11.11.11.11</address>
              <mask>255.255.255.255</mask>
            </primary>
          </address>
        </ip>
      </Loopback>
    </interface>
  </native>
</config>
"""

FILTRO = """
<native xmlns="http://cisco.com/ns/yang/Cisco-IOS-XE-native">
  <hostname/>
  <interface>
    <Loopback>
      <name>11</name>
    </Loopback>
  </interface>
</native>
"""


def main():
    print("CONFIGURACION DEL ROUTER MEDIANTE NETCONF")
    print("Fecha y hora:", datetime.now().astimezone().isoformat(
        timespec="seconds"
    ))

    clave = getpass("Contraseña del usuario braulio: ")

    with manager.connect(
        host="192.168.56.101",
        port=830,
        username="braulio",
        password=clave,
        # Verificacion de identidad omitida solo en este laboratorio.
        hostkey_verify=False,
        allow_agent=False,
        look_for_keys=False,
        timeout=60
    ) as conexion:
        print("\nConexion NETCONF establecida.")
        print("Identificador de sesion:", conexion.session_id)

        respuesta = conexion.edit_config(
            target="running",
            config=CONFIGURACION,
            default_operation="merge"
        )

        print("\nRESPUESTA DEL ROUTER")
        print(respuesta.xml)

        resultado = conexion.get_config(
            source="running",
            filter=("subtree", FILTRO)
        )

        print("\nVERIFICACION DE LA CONFIGURACION")
        print(parseString(resultado.data_xml).toprettyxml())

    print("Sesion NETCONF cerrada.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nPrograma cancelado.")
    except Exception as error:
        print("No se pudo completar la operacion:")
        print(type(error).__name__, str(error))
