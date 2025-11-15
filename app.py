from flask import Flask, render_template, request, redirect, url_for
import psycopg2, os, logging

app = Flask(__name__)

# ---------------------- DATABASE ----------------------------------
def get_db():
    db_host = os.environ.get("DB_HOST", "localhost")
    db_name = os.environ.get("DB_NAME", "postgres")
    db_user = os.environ.get("DB_USER", "postgres")
    db_password = os.environ.get("DB_PASSWORD", "satven")
    db_port = os.environ.get("DB_PORT", "5432")

    try:
        conn = psycopg2.connect(
            host=db_host,
            dbname=db_name,
            user=db_user,
            password=db_password,
            port=db_port
        )
        return conn
    except Exception:
        logging.exception("Database connection error")
        return None

# Create table
# def create_table():
#     con = get_db()
#     cur = con.cursor()
#     cur.execute("""
#         CREATE TABLE IF NOT EXISTS users (
#             id SERIAL PRIMARY KEY,
#             name VARCHAR(100),
#             email VARCHAR(100)
#         )
#     """)
#     con.commit()
#     con.close()

# create_table()

# ---------------------- ROUTES ------------------------------------

@app.route("/")
def index():
    con = get_db()
    cur = con.cursor()
    cur.execute("SELECT * FROM users ORDER BY id")
    users = cur.fetchall()
    con.close()
    return render_template("index.html", users=users)

@app.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]

        con = get_db()
        cur = con.cursor()
        cur.execute("INSERT INTO users (name, email) VALUES (%s, %s)", (name, email))
        con.commit()
        con.close()

        return redirect(url_for("index"))

    return render_template("add.html")

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    con = get_db()
    cur = con.cursor()

    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]

        cur.execute("UPDATE users SET name=%s, email=%s WHERE id=%s", (name, email, id))
        con.commit()
        con.close()

        return redirect(url_for("index"))

    cur.execute("SELECT * FROM users WHERE id=%s", (id,))
    user = cur.fetchone()
    con.close()

    return render_template("edit.html", user=user)

@app.route("/delete/<int:id>")
def delete(id):
    con = get_db()
    cur = con.cursor()
    cur.execute("DELETE FROM users WHERE id=%s", (id,))
    con.commit()
    con.close()
    return redirect(url_for("index"))

# ---------------------- RUN ---------------------------------------

if __name__ == "__main__":
    app.run(debug=True)
