from flask import Flask, render_template, request, redirect, session, g
import sqlite3

app = Flask(__name__)
app.secret_key = "secretkey"
DATABASE = "hw13.db"


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def logged_in():
    return session.get("logged_in")


@app.route("/")
def home():
    return redirect("/login")


@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""

    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        if username == "admin" and password == "password":
            session["logged_in"] = True
            return redirect("/dashboard")
        else:
            error = "Invalid username or password"

    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


@app.route("/dashboard")
def dashboard():
    if not logged_in():
        return redirect("/login")

    db = get_db()
    students = db.execute("SELECT * FROM students").fetchall()
    quizzes = db.execute("SELECT * FROM quizzes").fetchall()

    return render_template("dashboard.html", students=students, quizzes=quizzes)


@app.route("/student/add", methods=["GET", "POST"])
def add_student():
    if not logged_in():
        return redirect("/login")

    error = ""

    if request.method == "POST":
        first_name = request.form.get("first_name", "").strip()
        last_name = request.form.get("last_name", "").strip()

        if first_name == "" or last_name == "":
            error = "Both first name and last name are required"
        else:
            db = get_db()
            db.execute(
                "INSERT INTO students (first_name, last_name) VALUES (?, ?)",
                (first_name, last_name)
            )
            db.commit()
            return redirect("/dashboard")

    return render_template("add_student.html", error=error)


@app.route("/quiz/add", methods=["GET", "POST"])
def add_quiz():
    if not logged_in():
        return redirect("/login")

    error = ""

    if request.method == "POST":
        subject = request.form.get("subject", "").strip()
        quiz_date = request.form.get("quiz_date", "").strip()
        num_questions = request.form.get("num_questions", "").strip()

        if subject == "" or quiz_date == "" or num_questions == "":
            error = "All fields are required"
        elif not num_questions.isdigit():
            error = "Number of questions must be a number"
        else:
            db = get_db()
            db.execute(
                "INSERT INTO quizzes (subject, quiz_date, num_questions) VALUES (?, ?, ?)",
                (subject, quiz_date, int(num_questions))
            )
            db.commit()
            return redirect("/dashboard")

    return render_template("add_quiz.html", error=error)


@app.route("/student/<int:student_id>")
def student_results(student_id):
    if not logged_in():
        return redirect("/login")

    db = get_db()
    student = db.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()

    if student is None:
        return "Student not found"

    results = db.execute("""
        SELECT quizzes.id AS quiz_id, quizzes.subject, quizzes.quiz_date, results.score
        FROM results
        JOIN quizzes ON results.quiz_id = quizzes.id
        WHERE results.student_id = ?
    """, (student_id,)).fetchall()

    return render_template("student_results.html", student=student, results=results)


@app.route("/results/add", methods=["GET", "POST"])
def add_result():
    if not logged_in():
        return redirect("/login")

    db = get_db()
    students = db.execute("SELECT * FROM students").fetchall()
    quizzes = db.execute("SELECT * FROM quizzes").fetchall()
    error = ""

    if request.method == "POST":
        student_id = request.form.get("student_id", "").strip()
        quiz_id = request.form.get("quiz_id", "").strip()
        score = request.form.get("score", "").strip()

        if student_id == "" or quiz_id == "" or score == "":
            error = "All fields are required"
        elif not score.isdigit():
            error = "Score must be a number"
        else:
            db.execute(
                "INSERT INTO results (student_id, quiz_id, score) VALUES (?, ?, ?)",
                (int(student_id), int(quiz_id), int(score))
            )
            db.commit()
            return redirect("/dashboard")

    return render_template("add_result.html", students=students, quizzes=quizzes, error=error)


if __name__ == "__main__":
    app.run()