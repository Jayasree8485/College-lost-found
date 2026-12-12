
from flask import Flask, render_template, request, redirect, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "college-lost-found-secret-key"

def create_table():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_type TEXT,
            item_name TEXT,
            description TEXT,
            location TEXT,
            contact TEXT
        )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )
""")

    conn.commit()
    conn.close()


@app.route("/")
def home():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM items ORDER BY id DESC")
    items = cursor.fetchall()

    conn.close()

    return render_template("index.html", items=items)


@app.route("/report")
def report():
    return render_template("report_item.html")


@app.route("/report", methods=["POST"])
def submit_report():

    item_type = request.form.get("item_type")
    item_name = request.form.get("item_name")
    description = request.form.get("description")
    location = request.form.get("location")
    contact = request.form.get("contact")

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO items
        (item_type, item_name, description, location, contact)
        VALUES (?, ?, ?, ?, ?)
    """, (item_type, item_name, description, location, contact))

    conn.commit()
    conn.close()

    return "Report submitted and saved successfully!"

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")

        hashed_password = generate_password_hash(password)

        try:
            conn = sqlite3.connect("database.db")
            cursor = conn.cursor()

            cursor.execute(
                "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                (name, email, hashed_password)
            )

            conn.commit()
            conn.close()

            return "Registration successful! <a href='/login'>Login here</a>"

        except sqlite3.IntegrityError:
            return "Email already registered!"

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        )

        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user[3], password):
            session["user_id"] = user[0]
            session["user_name"] = user[1]

            return redirect("/")

        return "Invalid email or password!"
    

    return render_template("login.html")



if __name__ == "__main__":
    create_table()
    app.run(debug=True)
