import os
from functools import wraps
from datetime import datetime
from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session, jsonify
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

# Initialize Flask App
app = Flask(__name__)

# Configure Session
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Connect to Database
db = SQL("sqlite:///me.db")

# تفعيل عمود "تم" تلقائياً في الداتابيز لو مش موجود
try:
    db.execute("ALTER TABLE todos ADD COLUMN is_done INTEGER DEFAULT 0;")
except Exception as e:
    pass

# Login Required Decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")
        return f(*args, **kwargs)
    return decorated_function

@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/")
@login_required
def index():
    """Home Page - Displays To-Do List"""
    todos = db.execute("SELECT * FROM todos WHERE user_id = ?", session["user_id"])

    # التأكد لو المستخدم عنده مهام، وهل كلها خلصت؟
    has_todos = len(todos) > 0
    all_done = has_todos and all(todo["is_done"] == 1 for todo in todos)

    return render_template("index.html", todos=todos, all_done=all_done, has_todos=has_todos)


@app.route("/register", methods=["GET", "POST"])
def register():
    """Register New Account"""
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")

        if not username or not password or not confirmation:
            return "Please fill in all fields!", 400

        if password != confirmation:
            return "Passwords do not match!", 400

        hash_password = generate_password_hash(password)
        try:
            db.execute("INSERT INTO users (username, hash) VALUES(?, ?)", username, hash_password)
        except:
            return "Username already exists!", 400

        return redirect("/login")
    else:
        return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log User In"""
    session.clear()

    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if not username or not password:
            return "Username and password are required!", 400

        rows = db.execute("SELECT * FROM users WHERE username = ?", username)

        if len(rows) != 1 or not check_password_hash(rows[0]["hash"], password):
            return "Invalid username and/or password!", 403

        session["user_id"] = rows[0]["id"]
        return redirect("/")
    else:
        return render_template("login.html")


@app.route("/logout")
def logout():
    """Log User Out"""
    session.clear()
    return redirect("/")


# --- TO-DO LIST ROUTES ---

@app.route("/add_todo", methods=["POST"])
@login_required
def add_todo():
    """Add a new task"""
    task = request.form.get("task")
    if task:
        db.execute("INSERT INTO todos (user_id, task) VALUES (?, ?)", session["user_id"], task)
    return redirect("/")


@app.route("/toggle_todo/<int:todo_id>")
@login_required
def toggle_todo(todo_id):
    """تغيير حالة المهمة بين مكتملة وغير مكتملة"""
    todo = db.execute("SELECT is_done FROM todos WHERE id = ? AND user_id = ?", todo_id, session["user_id"])
    if todo:
        new_status = 1 if todo[0]["is_done"] == 0 else 0
        db.execute("UPDATE todos SET is_done = ? WHERE id = ? AND user_id = ?", new_status, todo_id, session["user_id"])
    return redirect("/")


@app.route("/delete_todo/<int:todo_id>")
@login_required
def delete_todo(todo_id):
    """Delete a single task"""
    db.execute("DELETE FROM todos WHERE id = ? AND user_id = ?", todo_id, session["user_id"])
    return redirect("/")


@app.route("/delete_all_todos")
@login_required
def delete_all_todos():
    """Delete all tasks for current user"""
    db.execute("DELETE FROM todos WHERE user_id = ?", session["user_id"])
    return redirect("/")


# --- MOOD TRACKER ROUTE ---

@app.route("/set_mood", methods=["POST"])
@login_required
def set_mood():
    """Save mood and return calculated percentage"""
    data = request.get_json()
    emoji = data.get("emoji")
    user_id = session["user_id"]

    if not emoji:
        return jsonify({"error": "No emoji provided"}), 400

    db.execute("INSERT INTO moods (user_id, mood_emoji) VALUES (?, ?)", user_id, emoji)

    total_moods = db.execute("""
        SELECT COUNT(*) as count FROM moods
        WHERE user_id = ? AND timestamp >= datetime('now', '-7 days', 'localtime')
    """, user_id)[0]["count"]

    specific_mood = db.execute("""
        SELECT COUNT(*) as count FROM moods
        WHERE user_id = ? AND mood_emoji = ? AND timestamp >= datetime('now', '-7 days', 'localtime')
    """, user_id, emoji)[0]["count"]

    percentage = int((specific_mood / total_moods) * 100) if total_moods > 0 else 100

    return jsonify({"percentage": percentage})


# --- NOTEBOOK ROUTES ---

@app.route("/notebook", methods=["GET", "POST"])
@login_required
def notebook():
    """Notebook Page - Save and display notes"""
    if request.method == "POST":
        title = request.form.get("title")
        content = request.form.get("content")
        date = request.form.get("date")
        user_time = request.form.get("time")

        if title and content and date and user_time:
            db.execute("INSERT INTO notes (user_id, title, content, date, time) VALUES (?, ?, ?, ?, ?)",
                       session["user_id"], title, content, date, user_time)
            return redirect("/")

    notes = db.execute("SELECT * FROM notes WHERE user_id = ? ORDER BY id DESC", session["user_id"])
    return render_template("notebook.html", notes=notes)


@app.route("/delete_note/<int:note_id>")
@login_required
def delete_note(note_id):
    """حذف نوت واحدة محددة"""
    db.execute("DELETE FROM notes WHERE id = ? AND user_id = ?", note_id, session["user_id"])
    return redirect("/notebook")


@app.route("/delete_all_notes")
@login_required
def delete_all_notes():
    """حذف كل النوتس"""
    db.execute("DELETE FROM notes WHERE user_id = ?", session["user_id"])
    return redirect("/notebook")


if __name__ == "__main__":
    app.run(debug=True)
