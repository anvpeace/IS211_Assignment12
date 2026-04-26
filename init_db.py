import sqlite3

connection = sqlite3.connect("hw13.db")

with open("schema.sql", "r") as file:
    connection.executescript(file.read())

connection.execute("INSERT INTO students (first_name, last_name) VALUES (?, ?)", ("John", "Smith"))
connection.execute(
    "INSERT INTO quizzes (subject, quiz_date, num_questions) VALUES (?, ?, ?)",
    ("Python Basics", "2015-02-05", 5)
)
connection.execute(
    "INSERT INTO results (student_id, quiz_id, score) VALUES (?, ?, ?)",
    (1, 1, 85)
)

connection.commit()
connection.close()

print("hw13.db created successfully.")