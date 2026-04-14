from flask import Flask, render_template, request, redirect, session
from datetime import datetime
import sqlite3

app = Flask(__name__)
app.secret_key = "segredo"

# Conectar banco
def get_db():
    return sqlite3.connect("database.db")

# Criar tabelas
def create_tables():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS faltas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        aluno TEXT,
        data TEXT
    )
    """)

    conn.commit()
    conn.close()

create_tables()

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = request.form["username"]
        password = request.form["password"]

        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM usuarios WHERE username=? AND password=?", (user, password))
        usuario = cursor.fetchone()

        conn.close()

        if usuario:
            session["user"] = user
            return redirect("/dashboard")
        else:
            return "Login inválido"

    return render_template("login.html")


@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "user" not in session:
        return redirect("/")

    conn = get_db()
    cursor = conn.cursor()

    if request.method == "POST":
        aluno = request.form["aluno"]

        data_manual = request.form.get("data")
        hora_manual = request.form.get("hora")

        if data_manual and hora_manual:
            data_final = f"{data_manual} {hora_manual}"
        else:
            data_final = datetime.now().strftime("%d/%m/%Y %H:%M")

        cursor.execute(
            "INSERT INTO faltas (aluno, data) VALUES (?, ?)",
            (aluno, data_final)
        )
        conn.commit()

    busca = request.args.get("busca")

    if busca:
        cursor.execute("SELECT * FROM faltas WHERE aluno LIKE ?", ('%' + busca + '%',))
    else:
        cursor.execute("SELECT * FROM faltas")

    faltas = cursor.fetchall()
    conn.close()

    return render_template("dashboard.html", faltas=faltas)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        user = request.form["username"]
        password = request.form["password"]

        conn = get_db()
        cursor = conn.cursor()

        # verificar se usuário já existe
        cursor.execute("SELECT * FROM usuarios WHERE username=?", (user,))
        existe = cursor.fetchone()

        if existe:
            conn.close()
            return "Usuário já existe!"

        cursor.execute("INSERT INTO usuarios (username, password) VALUES (?, ?)", (user, password))
        conn.commit()
        conn.close()

        return redirect("/")

    return render_template("register.html")

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/")

@app.route("/deletar/<int:id>")
def deletar(id):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM faltas WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect("/dashboard")


if __name__ == "__main__":
    app.run(debug=True)