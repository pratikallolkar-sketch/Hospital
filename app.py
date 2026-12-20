import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, g

app = Flask(__name__)

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE = os.path.join(BASE_DIR, "db.sqlite")


def get_db():
    """One connection per request."""
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Delete the old database if it exists, then create a fresh one."""
    if os.path.exists(DATABASE):
        os.remove(DATABASE)

    conn = sqlite3.connect(DATABASE)
    conn.execute(
        "CREATE TABLE patients (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL)"
    )
    conn.commit()
    conn.close()


# ---------- Create + Read ----------
@app.route("/", methods=["GET", "POST"])
def index():
    db = get_db()

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        if name:
            db.execute("INSERT INTO patients (name) VALUES (?)", (name,))
            db.commit()
        return redirect(url_for("index"))

    patients = db.execute("SELECT id, name FROM patients ORDER BY id DESC").fetchall()

    # If ?edit=<id> is present, that row is shown as an editable input
    edit_id = request.args.get("edit", type=int)
    return render_template("index.html", patients=patients, edit_id=edit_id)


# ---------- Update ----------
@app.route("/update/<int:patient_id>", methods=["POST"])
def update_patient(patient_id):
    name = request.form.get("name", "").strip()
    if name:
        db = get_db()
        db.execute("UPDATE patients SET name = ? WHERE id = ?", (name, patient_id))
        db.commit()
    return redirect(url_for("index"))


# ---------- Delete ----------
@app.route("/delete/<int:patient_id>", methods=["POST"])
def delete_patient(patient_id):
    db = get_db()
    db.execute("DELETE FROM patients WHERE id = ?", (patient_id,))
    db.commit()
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(debug=False)