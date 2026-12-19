
from flask import Flask, render_template, request, redirect, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "smartstudy_demo_secret_key"

def create_database():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS timetable (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            subject TEXT NOT NULL,
            study_date TEXT NOT NULL,
            study_time TEXT NOT NULL
        )
    """)


    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            subject TEXT NOT NULL,
            content TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            subject TEXT NOT NULL,
            hours INTEGER NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS assignments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            title TEXT NOT NULL,
            subject TEXT NOT NULL,
            due_date TEXT NOT NULL
        )
    """)




    conn.commit()
    conn.close()

create_database()

@app.route("/")
def home():
    return render_template("index.html")
@app.route("/dashboard")
def dashboard():
    if "student_id" not in session:
        return redirect("/login")

    return render_template("dashboard.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = generate_password_hash(request.form["password"])

        try:
            conn = sqlite3.connect("database.db")
            cursor = conn.cursor()

            cursor.execute(
                "INSERT INTO students (name, email, password) VALUES (?, ?, ?)",
                (name, email, password)
            )
            

            conn.commit()
            conn.close()

            return "Registration successful!"

        except sqlite3.IntegrityError:
            return "Email already registered!"

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM students WHERE email = ?", (email,)
        )
        student = cursor.fetchone()
        conn.close()

        if student and check_password_hash(student[3], password):
            session["student_id"] = student[0]
            return "Login successful!"

        return "Invalid email or password!"

    return render_template("login.html")

@app.route("/timetable", methods=["GET", "POST"])
def timetable():
    if "student_id" not in session:
        return redirect("/login")

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    if request.method == "POST":
        subject = request.form["subject"]
        study_date = request.form["study_date"]
        study_time = request.form["study_time"]

        cursor.execute(
            "INSERT INTO timetable (student_id, subject, study_date, study_time) VALUES (?, ?, ?, ?)",
            (session["student_id"], subject, study_date, study_time)
        )
        conn.commit()

    cursor.execute(
        "SELECT id, subject, study_date, study_time FROM timetable WHERE student_id = ? ORDER BY study_date, study_time",
        (session["student_id"],)
    )

    timetable_data = cursor.fetchall()
    conn.close()

    return render_template("timetable.html", timetable=timetable_data)

@app.route("/notes", methods=["GET", "POST"])
def notes():
    if "student_id" not in session:
        return redirect("/login")

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    if request.method == "POST":
        subject = request.form["subject"]
        content = request.form["content"]

        cursor.execute(
            "INSERT INTO notes (student_id, subject, content) VALUES (?, ?, ?)",
            (session["student_id"], subject, content)
        )
        conn.commit()

    cursor.execute(
        "SELECT id, subject, content FROM notes WHERE student_id = ? ORDER BY id DESC",
        (session["student_id"],)
    )

    notes_data = cursor.fetchall()
    conn.close()

    return render_template("notes.html", notes=notes_data)

@app.route("/quiz", methods=["GET", "POST"])
def quiz():
    if "student_id" not in session:
        return redirect("/login")

    if request.method == "POST":
        answers = {
            "q1": "A",
            "q2": "B",
            "q3": "A",
            "q4": "C",
            "q5": "B"
        }

        score = 0

        for question, correct_answer in answers.items():
            if request.form.get(question) == correct_answer:
                score += 1

        return render_template("quiz_result.html", score=score)

    return render_template("quiz.html")

@app.route("/progress", methods=["GET", "POST"])
def progress():
    if "student_id" not in session:
        return redirect("/login")

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    if request.method == "POST":
        subject = request.form["subject"]
        hours = request.form["hours"]

        cursor.execute(
            "INSERT INTO progress (student_id, subject, hours) VALUES (?, ?, ?)",
            (session["student_id"], subject, hours)
        )
        conn.commit()

    cursor.execute(
        "SELECT id, subject, hours FROM progress WHERE student_id = ?",
        (session["student_id"],)
    )

    progress_data = cursor.fetchall()

    cursor.execute(
        "SELECT SUM(hours) FROM progress WHERE student_id = ?",
        (session["student_id"],)
    )

    total_hours = cursor.fetchone()[0] or 0

    conn.close()

    return render_template(
        "progress.html",
        progress=progress_data,
        total_hours=total_hours
    )

@app.route("/assignments", methods=["GET", "POST"])
def assignments():
    if "student_id" not in session:
        return redirect("/login")

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    if request.method == "POST":
        title = request.form["title"]
        subject = request.form["subject"]
        due_date = request.form["due_date"]

        cursor.execute(
            "INSERT INTO assignments (student_id, title, subject, due_date) VALUES (?, ?, ?, ?)",
            (session["student_id"], title, subject, due_date)
        )
        conn.commit()

    cursor.execute(
        "SELECT id, title, subject, due_date FROM assignments WHERE student_id = ? ORDER BY due_date",
        (session["student_id"],)
    )

    assignments_data = cursor.fetchall()
    conn.close()

    return render_template("assignments.html", assignments=assignments_data)




@app.route("/logout")
def logout():
    session.pop("student_id", None)
    return redirect("/login")

if __name__ == "__main__":
    app.run(debug=True)
