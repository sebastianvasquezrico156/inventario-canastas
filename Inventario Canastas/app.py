from flask import Flask, render_template, request, redirect, url_for, jsonify
import sqlite3

app = Flask(__name__)
DB = "inventario.db"

def conectar():
    return sqlite3.connect(DB)

# ---------- BASE DE DATOS ----------
with conectar() as con:
    con.execute("""
    CREATE TABLE IF NOT EXISTS inventario (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        color TEXT,
        tamano TEXT,
        proveedor TEXT,
        cantidad_total INTEGER,
        cantidad_disponible INTEGER
    )
    """)

# ---------- PANTALLA PRINCIPAL ----------
@app.route("/")
def index():
    with conectar() as con:
        cur = con.cursor()
        cur.execute("SELECT * FROM inventario")
        inventario = cur.fetchall()
    return render_template("index.html", inventario=inventario)

# ---------- INGRESO ----------
@app.route("/ingreso", methods=["POST"])
def ingreso():
    color = request.form["color"]
    tamano = request.form["tamano"]
    proveedor = request.form["proveedor"]
    cantidad = int(request.form["cantidad"])

    with conectar() as con:
        con.execute("""
        INSERT INTO inventario
        (color, tamano, proveedor, cantidad_total, cantidad_disponible)
        VALUES (?, ?, ?, ?, ?)
        """, (color, tamano, proveedor, cantidad, cantidad))

    return redirect(url_for("index"))

# ---------- DESPACHO ----------
@app.route("/despacho/<int:id>", methods=["POST"])
def despacho(id):
    cantidad = int(request.form["cantidad"])

    with conectar() as con:
        cur = con.cursor()
        cur.execute("SELECT cantidad_disponible FROM inventario WHERE id = ?", (id,))
        disponible = cur.fetchone()[0]

        if cantidad <= disponible:
            con.execute("""
            UPDATE inventario
            SET cantidad_disponible = cantidad_disponible - ?
            WHERE id = ?
            """, (cantidad, id))

    return redirect(url_for("index"))

# ---------- ARRANQUE ----------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)