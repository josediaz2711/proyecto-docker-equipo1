import os
import re

import pymysql
from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)


def ejecutar(sql, datos=()):
    con = pymysql.connect(
        host=os.environ["DB_HOST"],
        port=int(os.environ.get("DB_PORT", "3306")),
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        database=os.environ["DB_NAME"],
        charset="utf8mb4",
        connect_timeout=3,
    )
    try:
        with con.cursor() as cur:
            cur.execute(sql, datos)
            filas = cur.fetchall()
        con.commit()
        return filas
    finally:
        con.close()


def pagina(error=None, codigo=200, editar=None):
    try:
        estudiantes = ejecutar("SELECT cedula, nombre_completo, carrera, correo "
                               "FROM estudiantes ORDER BY creado_en")
        elegido = request.args.get("editar")
        editar = editar or next((e for e in estudiantes if e[0] == elegido), None)
    except pymysql.MySQLError:
        app.logger.exception("No se pudo consultar la base de datos")
        estudiantes, error, codigo = None, "No hay conexión con la base de datos.", 503
    return render_template("index.html", estudiantes=estudiantes,
                           error=error, editar=editar), codigo


def leer_formulario():
    campos = ("cedula", "nombre_completo", "carrera", "correo")
    datos = [request.form.get(c, "").strip() for c in campos]
    limites = (20, 120, 100, 254)
    if not all(datos) or any(len(d) > n for d, n in zip(datos, limites)):
        return datos, "Completa todos los campos correctamente."
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", datos[3]):
        return datos, "El correo no es válido."
    return datos, None


def guardar(sql, datos, editar=None):
    try:
        ejecutar(sql, datos)
    except pymysql.IntegrityError:
        return pagina("Esa cédula o ese correo ya están registrados.", 409, editar)
    except pymysql.MySQLError:
        app.logger.exception("No se pudo guardar el cambio")
        return pagina("No se pudo guardar en la base de datos.", 503, editar)
    return redirect(url_for("inicio"))


@app.get("/")
def inicio():
    return pagina()


@app.post("/")
def registrar():
    datos, error = leer_formulario()
    if error:
        return pagina(error, 400)
    return guardar("INSERT INTO estudiantes "
                   "(cedula, nombre_completo, carrera, correo) "
                   "VALUES (%s, %s, %s, %s)", datos)


@app.post("/editar")
def actualizar():
    datos, error = leer_formulario()
    if error:
        return pagina(error, 400, datos)
    cedula, nombre, carrera, correo = datos
    return guardar("UPDATE estudiantes SET nombre_completo=%s, carrera=%s, "
                   "correo=%s WHERE cedula=%s",
                   (nombre, carrera, correo, cedula), datos)


@app.post("/eliminar")
def eliminar():
    return guardar("DELETE FROM estudiantes WHERE cedula=%s",
                   (request.form.get("cedula", ""),))
