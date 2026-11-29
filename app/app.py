import os
import re

import pymysql
from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)


def conectar():
    return pymysql.connect(
        host=os.environ["DB_HOST"],
        port=int(os.environ.get("DB_PORT", "3306")),
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        database=os.environ["DB_NAME"],
        charset="utf8mb4",
        connect_timeout=3,
    )


def pagina(error=None, codigo=200):
    try:
        con = conectar()
        try:
            with con.cursor() as cur:
                cur.execute("SELECT cedula, nombre_completo, carrera, correo "
                            "FROM estudiantes ORDER BY creado_en")
                estudiantes = cur.fetchall()
        finally:
            con.close()
    except pymysql.MySQLError:
        app.logger.exception("No se pudo consultar la base de datos")
        estudiantes, error, codigo = None, "No hay conexión con la base de datos.", 503
    return render_template("index.html", estudiantes=estudiantes, error=error), codigo


@app.get("/")
def inicio():
    return pagina()


@app.post("/")
def registrar():
    campos = ("cedula", "nombre_completo", "carrera", "correo")
    datos = [request.form.get(c, "").strip() for c in campos]
    limites = (20, 120, 100, 254)
    if not all(datos) or any(len(d) > n for d, n in zip(datos, limites)):
        return pagina("Completa todos los campos correctamente.", 400)
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", datos[3]):
        return pagina("El correo no es válido.", 400)
    try:
        con = conectar()
        try:
            with con.cursor() as cur:
                cur.execute("INSERT INTO estudiantes "
                            "(cedula, nombre_completo, carrera, correo) "
                            "VALUES (%s, %s, %s, %s)", datos)
            con.commit()
        finally:
            con.close()
    except pymysql.IntegrityError:
        return pagina("Esa cédula o ese correo ya están registrados.", 409)
    except pymysql.MySQLError:
        app.logger.exception("No se pudo guardar el estudiante")
        return pagina("No se pudo guardar en la base de datos.", 503)
    return redirect(url_for("inicio"))
