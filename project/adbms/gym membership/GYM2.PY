# app.py
from flask import Flask, render_template_string, request, redirect, url_for, session, flash
import sqlite3, os
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "supersecretkey"

DB_FILE = "gymshop.db"

# --- DB Helper ---
def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.executescript("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS products(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        description TEXT,
        price REAL NOT NULL
    );
    """)
    # Add sample products if not exist
    if cur.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 0:
        sample = [
            ("1 Month Basic", "Access to gym equipment", 499),
            ("3 Month Standard", "Includes 1 PT session", 1299),
            ("12 Month Premium", "Unlimited access + classes", 4999),
        ]
        cur.executemany("INSERT INTO products(name, description, price) VALUES (?, ?, ?)", sample)
    conn.commit()
    conn.close()

if not os.path.exists(DB_FILE):
    init_db()

# --- Templates ---
base = """
<!doctype html>
<html lang="en">
<head>
  <title>GymShop</title>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css">
</head>
<body class="bg-light">
<nav class="navbar navbar-expand-lg navbar-dark bg-dark">
  <div class="container">
    <a class="navbar-brand" href="/">🏋️‍♂️ GymShop</a>
    <ul class="navbar-nav ms-auto">
      {% if session.get('user') %}
        <li class="nav-item"><a class="nav-link">Hi {{session['user']}}</a></li>
        <li class="nav-item"><a class="nav-link" href="/logout">Logout</a></li>
      {% else %}
        <li class="nav-item"><a class="nav-link" href="/login">Login</a></li>
        <li class="nav-item"><a class="nav-link" href="/register">Register</a></li>
      {% endif %}
    </ul>
  </div>
</nav>
<div class="container mt-4">
  {% with msgs = get_flashed_messages() %}
    {% for m in msgs %}
      <div class="alert alert-info">{{m}}</div>
    {% endfor %}
  {% endwith %}
  {{ body|safe }}
</div>
</body>
</html>
"""

# --- Routes ---

@app.route('/')
def home():
    conn = get_db()
    products = conn.execute("SELECT * FROM products").fetchall()
    conn.close()
    cards = "".join([
        f"""
        <div class='col-md-4'>
            <div class='card mb-3 shadow'>
                <div class='card-body'>
                    <h5>{p['name']}</h5>
                    <p>{p['description']}</p>
                    <p>₹{p['price']}</p>
                </div>
            </div>
        </div>""" for p in products
    ])
    html = f"<h2>Membership Plans</h2><div class='row'>{cards}</div>"
    return render_template_string(base, body=html)

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        u, p = request.form['username'], request.form['password']
        if not u or not p:
            flash("Please enter username & password")
            return redirect('/register')
        conn = get_db()
        try:
            conn.execute("INSERT INTO users(username, password_hash) VALUES (?, ?)", 
                         (u, generate_password_hash(p)))
            conn.commit()
            flash("Registration successful! Please login.")
            return redirect('/login')
        except sqlite3.IntegrityError:
            flash("Username already exists.")
        finally:
            conn.close()
    html = """
    <h2>Register</h2>
    <form method="post">
      <input class="form-control mb-2" name="username" placeholder="Username">
      <input class="form-control mb-2" type="password" name="password" placeholder="Password">
      <button class="btn btn-primary">Register</button>
    </form>"""
    return render_template_string(base, body=html)

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        u, p = request.form['username'], request.form['password']
        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE username=?", (u,)).fetchone()
        conn.close()
        if user and check_password_hash(user['password_hash'], p):
            session['user'] = user['username']
            flash("Login successful!")
            return redirect('/')
        flash("Invalid credentials.")
    html = """
    <h2>Login</h2>
    <form method="post">
      <input class="form-control mb-2" name="username" placeholder="Username">
      <input class="form-control mb-2" type="password" name="password" placeholder="Password">
      <button class="btn btn-primary">Login</button>
    </form>"""
    return render_template_string(base, body=html)

@app.route('/logout')
def logout():
    session.clear()
    flash("Logged out.")
    return redirect('/')

if __name__ == "__main__":
    app.run(debug=True)
