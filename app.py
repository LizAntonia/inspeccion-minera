from flask import Flask, render_template, request, redirect
import sqlite3
import os
from reportlab.pdfgen import canvas

app = Flask(__name__)

# ---------------- CARPETAS ----------------
os.makedirs("reports", exist_ok=True)
os.makedirs("uploads", exist_ok=True)

# ---------------- BASE DE DATOS ----------------
def init_db():
    conn = sqlite3.connect("inspecciones.db")
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS inspecciones (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ot TEXT,
        fecha TEXT,
        inspector TEXT,
        area TEXT,
        tag_equipo TEXT,
        nombre_equipo TEXT,

        estado_estructural TEXT,
        deformaciones TEXT,
        corrosion TEXT,
        desgaste TEXT,
        pernadura TEXT,
        soldadura TEXT,
        fugas TEXT,
        filtraciones TEXT,
        acumulacion TEXT,
        reparaciones TEXT,
        operatividad TEXT,

        descripcion TEXT,
        equipo_relacionado TEXT,
        ubicacion TEXT,
        recomendaciones TEXT,
        detalles TEXT,
        firma TEXT,

        pdf TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

# ---------------- HOME ----------------
@app.route("/")
def index():
    return render_template("formulario.html")

# ---------------- GUARDAR ----------------
@app.route("/guardar", methods=["POST"])
def guardar():

    f = request.form

    ot = f.get("ot", "SIN_OT")
    fecha = f.get("fecha", "")
    inspector = f.get("inspector", "")
    area = f.get("area", "")
    tag_equipo = f.get("tag_equipo", "")
    nombre_equipo = f.get("nombre_equipo", "")

    estado = f.get("estado_estructural", "")
    deformaciones = f.get("deformaciones", "")
    corrosion = f.get("corrosion", "")
    desgaste = f.get("desgaste", "")
    pernadura = f.get("pernadura", "")
    soldadura = f.get("soldadura", "")
    fugas = f.get("fugas", "")
    filtraciones = f.get("filtraciones", "")
    acumulacion = f.get("acumulacion", "")
    reparaciones = f.get("reparaciones", "")
    operatividad = f.get("operatividad", "")

    descripcion = f.get("descripcion", "")
    equipo_relacionado = f.get("equipo_relacionado", "")
    ubicacion = f.get("ubicacion", "")
    detalles = f.get("detalles", "")
    firma = f.get("firma", "")

    recomendaciones = ",".join(f.getlist("recomendaciones"))

    pdf_name = f"informe_{ot}.pdf"
    pdf_path = os.path.join("reports", pdf_name)

    generar_pdf(pdf_path, f)

    conn = sqlite3.connect("inspecciones.db")
    c = conn.cursor()

    c.execute("""
    INSERT INTO inspecciones (
        ot, fecha, inspector, area, tag_equipo, nombre_equipo,

        estado_estructural, deformaciones, corrosion, desgaste,
        pernadura, soldadura, fugas, filtraciones, acumulacion,
        reparaciones, operatividad,

        descripcion, equipo_relacionado, ubicacion,
        recomendaciones, detalles, firma, pdf
    ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, (
        ot, fecha, inspector, area, tag_equipo, nombre_equipo,

        estado, deformaciones, corrosion, desgaste,
        pernadura, soldadura, fugas, filtraciones, acumulacion,
        reparaciones, operatividad,

        descripcion, equipo_relacionado, ubicacion,
        recomendaciones, detalles, firma, pdf_name
    ))

    conn.commit()
    conn.close()

    return redirect("/")

# ---------------- PDF PRO MINERO ----------------
def generar_pdf(path, data):

    c = canvas.Canvas(path)

    # HEADER
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, 800, "INFORME DE INSPECCIÓN MECÁNICA MINERA")

    c.setFont("Helvetica", 11)
    c.drawString(50, 780, f"OT: {data.get('ot','')}")
    c.drawString(50, 765, f"Fecha: {data.get('fecha','')}")
    c.drawString(50, 750, f"Inspector: {data.get('inspector','')}")
    c.drawString(50, 735, f"Área: {data.get('area','')}")
    c.drawString(50, 720, f"Equipo: {data.get('nombre_equipo','')}")

    y = 690

    # EVALUACIÓN
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "EVALUACIÓN DEL EQUIPO")
    y -= 20

    campos = [
        "estado_estructural",
        "deformaciones",
        "corrosion",
        "desgaste",
        "pernadura",
        "soldadura",
        "fugas",
        "filtraciones",
        "acumulacion",
        "reparaciones",
        "operatividad"
    ]

    c.setFont("Helvetica", 10)

    for campo in campos:
        c.drawString(60, y, f"{campo}: {data.get(campo,'')}")
        y -= 15

        if y < 100:
            c.showPage()
            y = 800

    # OBSERVACIONES
    y -= 10
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "OBSERVACIONES")
    y -= 20

    c.setFont("Helvetica", 10)
    c.drawString(60, y, data.get("descripcion",""))
    y -= 20
    c.drawString(60, y, data.get("ubicacion",""))
    y -= 20
    c.drawString(60, y, data.get("equipo_relacionado",""))
    y -= 40

    # RECOMENDACIONES
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "RECOMENDACIONES")
    y -= 20

    c.setFont("Helvetica", 10)
    c.drawString(60, y, data.get("recomendaciones",""))
    y -= 40

    # FIRMA
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "FIRMA INSPECTOR")
    y -= 20

    c.setFont("Helvetica", 10)
    c.drawString(60, y, data.get("firma",""))

    c.save()

# ---------------- HISTORIAL ----------------
@app.route("/historial")
def historial():

    conn = sqlite3.connect("inspecciones.db")
    c = conn.cursor()

    c.execute("SELECT * FROM inspecciones ORDER BY id DESC")
    datos = c.fetchall()

    conn.close()

    return render_template("historial.html", datos=datos)

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)