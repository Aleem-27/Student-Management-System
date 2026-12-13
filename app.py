
import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash


def create_app(test_config=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "student-management-secret"
    app.config["DATABASE"] = os.path.join(app.instance_path, "students.db")

    if test_config:
        app.config.update(test_config)

    os.makedirs(app.instance_path, exist_ok=True)

    def get_db():
        db = sqlite3.connect(app.config["DATABASE"])
        db.row_factory = sqlite3.Row
        return db

    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                course TEXT NOT NULL
            )
        """)

    @app.route("/")
    def index():
        with get_db() as db:
            students = db.execute(
                "SELECT * FROM students ORDER BY id DESC"
            ).fetchall()
        return render_template("index.html", students=students)

    @app.route("/add", methods=["POST"])
    def add_student():
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        course = request.form.get("course", "").strip()

        if not all([name, email, course]):
            flash("All fields are required.")
            return redirect(url_for("index"))

        with get_db() as db:
            db.execute(
                "INSERT INTO students (name, email, course) VALUES (?, ?, ?)",
                (name, email, course)
            )

        flash("Student added successfully!")
        return redirect(url_for("index"))

    @app.route("/update/<int:student_id>", methods=["POST"])
    def update_student(student_id):
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        course = request.form.get("course", "").strip()

        if not all([name, email, course]):
            flash("All fields are required.")
            return redirect(url_for("index"))

        with get_db() as db:
            db.execute(
                "UPDATE students SET name=?, email=?, course=? WHERE id=?",
                (name, email, course, student_id)
            )

        flash("Student updated successfully!")
        return redirect(url_for("index"))

    @app.route("/delete/<int:student_id>", methods=["POST"])
    def delete_student(student_id):
        with get_db() as db:
            db.execute(
                "DELETE FROM students WHERE id=?", (student_id,)
            )

        flash("Student deleted successfully!")
        return redirect(url_for("index"))

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
