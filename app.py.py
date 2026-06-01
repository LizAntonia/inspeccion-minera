from flask import Flask, render_template, request, redirect, send_file
import sqlite3
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os

app = Flask(__name__)

DB = "inspecciones.db"


# ---------------- BASE DE DATOS ----------------
def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS inspecciones (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ot TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS equipos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        inspeccion_id INTEGER,
        tag TEXT,
        nombre TEXT,
        estructural TEXT,
        pernadura TEXT,
        operatividad TEXT
    )
    """)

    conn.commit()
    conn.close()


# ---------------- HOME ----------------
@app.route("/")
def index():
    return render_template("formulario.html")


# ---------------- GUARDAR ----------------
@app.route("/guardar", methods=["POST"])
def guardar():
    ot = request.form.get("ot")

    tags = request.form.getlist("tag_equipo")
    nombres = request.form.getlist("nombre_equipo")
    estructurales = request.form.getlist("estructural")
    pernaduras = request.form.getlist("pernadura")
    operatividades = request.form.getlist("operatividad")

    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("INSERT INTO inspecciones (ot) VALUES (?)", (ot,))
    inspeccion_id = c.lastrowid

    for i in range(len(tags)):
        c.execute("""
            INSERT INTO equipos 
            (inspeccion_id, tag, nombre, estructural, pernadura, operatividad)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            inspeccion_id,
            tags[i],
            nombres[i],
            estructurales[i],
            pernaduras[i],
            operatividades[i]
        ))

    conn.commit()
    conn.close()

    return redirect("/")


# ---------------- HISTORIAL ----------------
@app.route("/historial")
def historial():
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("SELECT * FROM inspecciones")
    inspecciones = c.fetchall()

    conn.close()

    return render_template("historial.html", inspecciones=inspecciones)


# ---------------- PDF ----------------
@app.route("/pdf/<int:id>")
def pdf(id):
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("SELECT ot FROM inspecciones WHERE id=?", (id,))
    ot = c.fetchone()[0]

    c.execute("""
        SELECT tag, nombre, estructural, pernadura, operatividad 
        FROM equipos WHERE inspeccion_id=?
    """, (id,))

    equipos = c.fetchall()
    conn.close()

    if not os.path.exists("static"):
        os.makedirs("static")

    file_path = f"static/informe_{id}.pdf"

    pdf = canvas.Canvas(file_path, pagesize=letter)
    y = 750

    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, y, f"INSPECCIÓN MINERA - OT: {ot}")

    y -= 40
    pdf.setFont("Helvetica", 11)

    for e in equipos:
        tag, nombre, est, per, op = e

        pdf.drawString(50, y, f"TAG: {tag}")
        y -= 15
        pdf.drawString(50, y, f"Equipo: {nombre}")
        y -= 15
        pdf.drawString(50, y, f"Estructural: {est} | Pernadura: {per} | Operatividad: {op}")
        y -= 30

        if y < 100:
            pdf.showPage()
            y = 750

    pdf.save()

    return send_file(file_path, as_attachment=True)


# ---------------- MAIN ----------------
if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)