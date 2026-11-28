import argparse
import sqlite3
from pathlib import Path
from getpass import getpass
from datetime import datetime

from flask import Flask, request, render_template_string
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

app = Flask(__name__)
BASE_DATOS = Path(__file__).resolve().parent / "usuarios.db"

PAGINA = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="utf-8">
    <title>Examen Devnet - Usuarios</title>
</head>
<body>
    <h1>Validacion de usuarios - Examen Devnet</h1>
    <p>Fecha y hora: {{ fecha }}</p>

    <form method="post">
        <p>
            <label>Usuario:
                <input name="usuario" required>
            </label>
        </p>
        <p>
            <label>Contraseña:
                <input type="password" name="clave" required>
            </label>
        </p>
        <button type="submit">Validar usuario</button>
    </form>

    {% if mensaje %}
        <h2>{{ mensaje }}</h2>
    {% endif %}
</body>
</html>
"""


def inicializar_bd():
    with sqlite3.connect(str(BASE_DATOS)) as conexion:
        conexion.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL
            )
        """)


def registrar_usuario():
    usuario = input("Nombre del usuario: ").strip()
    clave = getpass("Contraseña: ")
    confirmacion = getpass("Repita la contraseña: ")

    if not usuario or not clave:
        print("El usuario y la contraseña son obligatorios.")
        return

    if clave != confirmacion:
        print("Las contraseñas no coinciden.")
        return

    hash_clave = generate_password_hash(
        clave,
        method="pbkdf2:sha256:600000",
        salt_length=16
    )

    try:
        with sqlite3.connect(str(BASE_DATOS)) as conexion:
            conexion.execute(
                "INSERT INTO usuarios (usuario, password_hash) "
                "VALUES (?, ?)",
                (usuario, hash_clave)
            )

        print("Usuario registrado:", usuario)
        print("Contraseña almacenada como hash.")
        print("Base de datos:", BASE_DATOS)

    except sqlite3.IntegrityError:
        print("Ese usuario ya existe.")


def credenciales_validas(usuario, clave):
    with sqlite3.connect(str(BASE_DATOS)) as conexion:
        fila = conexion.execute(
            "SELECT password_hash FROM usuarios WHERE usuario = ?",
            (usuario,)
        ).fetchone()

    if fila is None:
        return False

    return check_password_hash(fila[0], clave)


def validar_usuario():
    usuario = input("Nombre del usuario: ").strip()
    clave = getpass("Contraseña: ")

    if credenciales_validas(usuario, clave):
        print("VALIDACION CORRECTA:", usuario)
    else:
        print("VALIDACION RECHAZADA: usuario o contraseña incorrectos.")


@app.route("/", methods=["GET", "POST"])
def inicio():
    mensaje = ""
    estado = 200

    if request.method == "POST":
        usuario = request.form.get("usuario", "").strip()
        clave = request.form.get("clave", "")

        if credenciales_validas(usuario, clave):
            mensaje = "Validacion correcta: " + usuario
        else:
            mensaje = "Usuario o contraseña incorrectos."
            estado = 401

    fecha = datetime.now().astimezone().isoformat(
        timespec="seconds"
    )

    return render_template_string(
        PAGINA,
        mensaje=mensaje,
        fecha=fecha
    ), estado


def main():
    parser = argparse.ArgumentParser(
        description="Gestion de usuarios - Examen Devnet"
    )

    parser.add_argument(
        "accion",
        nargs="?",
        default="servir",
        choices=["crear", "validar", "servir"]
    )

    argumentos = parser.parse_args()
    inicializar_bd()

    print("Fecha y hora:", datetime.now().astimezone().isoformat(
        timespec="seconds"
    ))

    if argumentos.accion == "crear":
        registrar_usuario()
    elif argumentos.accion == "validar":
        validar_usuario()
    else:
        print("Sitio web: http://127.0.0.1:5800")
        app.run(host="127.0.0.1", port=5800, debug=False)


if __name__ == "__main__":
    main()
