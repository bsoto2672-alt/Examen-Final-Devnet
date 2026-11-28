try:
    vlan = int(input("Ingrese el numero de VLAN: "))

    if 1 <= vlan <= 1005:
        print("La VLAN corresponde al rango normal.")
    elif 1006 <= vlan <= 4094:
        print("La VLAN corresponde al rango extendido.")
    else:
        print("El numero no corresponde a una VLAN valida.")

except ValueError:
    print("Error: debe ingresar un numero entero.")
