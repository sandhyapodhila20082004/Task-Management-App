from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "ammu123"

@app.route("/")
def home():
    return "<h2>Welcome to Task Manager</h2>"

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("taskmanager.db")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO users(username, email, password) VALUES (?, ?, ?)",
            (username, email, password)
        )

        conn.commit()
        conn.close()

        return "Registration Successful!"

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        conn = sqlite3.connect("taskmanager.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username.strip(), password.strip())
        )

        user = cursor.fetchone()
        conn.close()

        if user:
            session["username"] = username
            return redirect("/dashboard")

        return "Invalid Username or Password"

    return render_template("login.html")

@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():

    conn = sqlite3.connect("taskmanager.db")
    cursor = conn.cursor()

    if request.method == "POST":

        task = request.form["task"]

        cursor.execute(
            "INSERT INTO tasks(username, task) VALUES(?, ?)",
            (session["username"], task)
        )

        conn.commit()

    cursor.execute("SELECT id, task FROM tasks WHERE username=?", (session["username"],))
    tasks = cursor.fetchall()

    conn.close()

    return render_template("dashboard.html", tasks=tasks)  

@app.route("/delete/<int:id>")
def delete(id):

    conn = sqlite3.connect("taskmanager.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM tasks WHERE id=?", (id,))

    conn.commit()
    conn.close()

    return redirect("/dashboard")   

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):

    conn = sqlite3.connect("taskmanager.db")
    cursor = conn.cursor()

    if request.method == "POST":

        new_task = request.form["task"]

        cursor.execute(
            "UPDATE tasks SET task=? WHERE id=?",
            (new_task, id)
        )

        conn.commit()
        conn.close()

        return redirect("/dashboard")

    cursor.execute(
        "SELECT * FROM tasks WHERE id=?",
        (id,)
    )

    task = cursor.fetchone()
    print(task)
    conn.close()

    return render_template("edit_task.html", task=task)    

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

if __name__ == "__main__":
    app.run(debug=True)