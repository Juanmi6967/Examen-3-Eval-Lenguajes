from flask import Flask, render_template, request, redirect, session, url_for
import sqlite3

app = Flask(__name__)
app.secret_key = "supersecreto123"

# ---------------------------------------
# BASE DE DATOS
# ---------------------------------------
def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""CREATE TABLE IF NOT EXISTS usuarios(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        password TEXT
    )""")

    cursor.execute("""CREATE TABLE IF NOT EXISTS proyectos(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        descripcion TEXT
    )""")

    cursor.execute("""CREATE TABLE IF NOT EXISTS categorias(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL
    )""")

    cursor.execute("""CREATE TABLE IF NOT EXISTS tareas(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        titulo TEXT NOT NULL,
        descripcion TEXT,
        estado TEXT DEFAULT 'Pendiente',
        usuario_id INTEGER,
        proyecto_id INTEGER,
        categoria_id INTEGER,
        FOREIGN KEY(usuario_id) REFERENCES usuarios(id),
        FOREIGN KEY(proyecto_id) REFERENCES proyectos(id),
        FOREIGN KEY(categoria_id) REFERENCES categorias(id)
    )""")

    cursor.execute("""CREATE TABLE IF NOT EXISTS clientes(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        telefono TEXT,
        email TEXT
    )""")

    cursor.execute("""CREATE TABLE IF NOT EXISTS pedidos(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cliente_id INTEGER,
        descripcion TEXT,
        estado TEXT DEFAULT 'Pendiente',
        FOREIGN KEY(cliente_id) REFERENCES clientes(id)
    )""")

    # ---------------------------------------
    # CREAR ADMIN SI NO EXISTE
    # ---------------------------------------
    cursor.execute("SELECT * FROM usuarios WHERE email='admin@admin.com'")
    if not cursor.fetchone():
        cursor.execute("INSERT INTO usuarios(nombre, email, password) VALUES ('Admin', 'admin@admin.com', 'admin')")
        print("✅ Usuario admin creado: admin@admin.com / admin")

    conn.commit()
    conn.close()

init_db()

# ---------------------------------------
# PROTECCIÓN DE RUTAS
# ---------------------------------------
def login_required(f):
    def wrapper(*args, **kwargs):
        if "usuario" not in session:
            return redirect("/login")
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

# ---------------------------------------
# LOGIN
# ---------------------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    email = request.form["email"]
    password = request.form["password"]

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, nombre FROM usuarios WHERE email=? AND password=?", (email, password))
    user = cursor.fetchone()
    conn.close()

    if user:
        session["usuario"] = user[1]
        return redirect("/")
    else:
        return render_template("login.html", error="Credenciales incorrectas")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# ---------------------------------------
# INICIO
# ---------------------------------------
@app.route("/")
@login_required
def index():
    return render_template("index.html")

# ---------------------------------------
# CRUD USUARIOS
# ---------------------------------------
@app.route("/usuarios")
@login_required
def usuarios():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM usuarios")
    data = cursor.fetchall()
    conn.close()
    return render_template("usuarios.html", usuarios=data)

@app.route("/usuarios/add", methods=["POST"])
@login_required
def usuarios_add():
    nombre = request.form["nombre"]
    email = request.form["email"]
    password = request.form["password"]

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO usuarios(nombre, email, password) VALUES (?, ?, ?)", 
                   (nombre, email, password))
    conn.commit()
    conn.close()
    return redirect("/usuarios")

@app.route("/usuarios/delete/<int:id>")
@login_required
def usuarios_delete(id):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM usuarios WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/usuarios")

# ---------------------------------------
# CRUD PROYECTOS
# ---------------------------------------
@app.route("/proyectos")
@login_required
def proyectos():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM proyectos")
    data = cursor.fetchall()
    conn.close()
    return render_template("proyectos.html", proyectos=data)

@app.route("/proyectos/add", methods=["POST"])
@login_required
def proyectos_add():
    nombre = request.form["nombre"]
    descripcion = request.form["descripcion"]

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO proyectos(nombre, descripcion) VALUES (?, ?)", 
                   (nombre, descripcion))
    conn.commit()
    conn.close()
    return redirect("/proyectos")

@app.route("/proyectos/delete/<int:id>")
@login_required
def proyectos_delete(id):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM proyectos WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/proyectos")

# ---------------------------------------
# CRUD CATEGORÍAS
# ---------------------------------------
@app.route("/categorias")
@login_required
def categorias():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM categorias")
    data = cursor.fetchall()
    conn.close()
    return render_template("categorias.html", categorias=data)

@app.route("/categorias/add", methods=["POST"])
@login_required
def categorias_add():
    nombre = request.form["nombre"]

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO categorias(nombre) VALUES (?)", (nombre,))
    conn.commit()
    conn.close()
    return redirect("/categorias")

@app.route("/categorias/delete/<int:id>")
@login_required
def categorias_delete(id):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM categorias WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/categorias")

# ---------------------------------------
# CRUD TAREAS
# ---------------------------------------
@app.route("/tareas")
@login_required
def tareas():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM tareas")
    tareas = cursor.fetchall()

    cursor.execute("SELECT * FROM usuarios")
    usuarios = cursor.fetchall()

    cursor.execute("SELECT * FROM proyectos")
    proyectos = cursor.fetchall()

    cursor.execute("SELECT * FROM categorias")
    categorias = cursor.fetchall()

    conn.close()

    return render_template("tareas.html", tareas=tareas, usuarios=usuarios, 
                           proyectos=proyectos, categorias=categorias)

@app.route("/tareas/add", methods=["POST"])
@login_required
def tareas_add():
    titulo = request.form["titulo"]
    descripcion = request.form["descripcion"]
    usuario_id = request.form["usuario_id"]
    proyecto_id = request.form["proyecto_id"]
    categoria_id = request.form["categoria_id"]

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("""INSERT INTO tareas(titulo, descripcion, usuario_id, proyecto_id, categoria_id)
                      VALUES (?, ?, ?, ?, ?)""",
                   (titulo, descripcion, usuario_id, proyecto_id, categoria_id))
    conn.commit()
    conn.close()
    return redirect("/tareas")

@app.route("/tareas/delete/<int:id>")
@login_required
def tareas_delete(id):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tareas WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/tareas")

# ---------------------------------------
# CRUD CLIENTES
# ---------------------------------------
@app.route("/clientes")
@login_required
def clientes():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM clientes")
    data = cursor.fetchall()
    conn.close()
    return render_template("clientes.html", clientes=data)

@app.route("/clientes/add", methods=["POST"])
@login_required
def clientes_add():
    nombre = request.form["nombre"]
    telefono = request.form["telefono"]
    email = request.form["email"]

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO clientes(nombre, telefono, email) VALUES (?, ?, ?)",
                   (nombre, telefono, email))
    conn.commit()
    conn.close()
    return redirect("/clientes")

@app.route("/clientes/delete/<int:id>")
@login_required
def clientes_delete(id):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM clientes WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/clientes")

# ---------------------------------------
# CRUD PEDIDOS
# ---------------------------------------
@app.route("/pedidos")
@login_required
def pedidos():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM pedidos")
    pedidos = cursor.fetchall()

    cursor.execute("SELECT * FROM clientes")
    clientes = cursor.fetchall()

    conn.close()
    return render_template("pedidos.html", pedidos=pedidos, clientes=clientes)

@app.route("/pedidos/add", methods=["POST"])
@login_required
def pedidos_add():
    cliente_id = request.form["cliente_id"]
    descripcion = request.form["descripcion"]

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO pedidos(cliente_id, descripcion) VALUES (?, ?)",
                   (cliente_id, descripcion))
    conn.commit()
    conn.close()

    return redirect("/pedidos")

@app.route("/pedidos/delete/<int:id>")
@login_required
def pedidos_delete(id):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM pedidos WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/pedidos")

# ---------------------------------------
# INICIAR APP
# ---------------------------------------
if __name__ == "__main__":
    app.run(debug=True)