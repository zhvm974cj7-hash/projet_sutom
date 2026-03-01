print("SUTOM SCRAPING + LEADERBOARD")

from flask import Flask, render_template, request, session, redirect
import requests
import base64
from datetime import datetime
import sqlite3
import time

app = Flask(__name__)
app.secret_key = "sutom_secret_key"

UUID_BASE = "34ccc522-c264-4e51-b293-fd5bd60ef7aa"

# ----------------------------
# DATABASE
# ----------------------------

def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS scores (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        score INTEGER,
        time INTEGER,
        attempts INTEGER,
        date TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

# ----------------------------
# SCRAPING MOT DU JOUR
# ----------------------------

def get_real_word():
    today = datetime.now().strftime("%Y-%m-%d")
    raw_string = f"{UUID_BASE}-{today}"
    encoded = base64.b64encode(raw_string.encode()).decode()
    url = f"https://sutom.nocle.fr/mots/{encoded}.txt"

    try:
        response = requests.get(url, timeout=5)
        return response.text.strip().upper()
    except:
        return "SUTOM"

# ----------------------------
# ROUTE PRINCIPALE
# ----------------------------

@app.route("/", methods=["GET", "POST"])
def index():

    today = datetime.now().strftime("%Y-%m-%d")

    if session.get("date") != today:
        session.clear()
        session["word"] = get_real_word()
        session["attempts"] = 0
        session["history"] = []
        session["date"] = today
        session["start_time"] = None

    word = session["word"]
    message = ""
    finished = False

    if request.method == "POST":

        if "username" in request.form:
            session["username"] = request.form["username"]
            session["start_time"] = time.time()
            return redirect("/")

        guess = request.form["guess"].upper()

        if len(guess) != len(word):
            message = f"Le mot doit faire {len(word)} lettres"
        else:
            result = check_word(guess, word)
            session["attempts"] += 1
            session["history"].append((guess, result))

            if guess == word:
                finished = True
                message = "Bravo ! 🎉"
                save_score()
            elif session["attempts"] >= 6:
                finished = True
                message = f"Perdu ! Le mot était {word}"
                save_score()

    return render_template(
        "index.html",
        history=session["history"],
        attempts=session["attempts"],
        message=message,
        finished=finished,
        first_letter=word[0],
        word_length=len(word),
        username=session.get("username")
    )

# ----------------------------
# LEADERBOARD
# ----------------------------

@app.route("/leaderboard")
def leaderboard():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT username, score, time, attempts
        FROM scores
        ORDER BY score DESC
        LIMIT 10
    """)

    results = cursor.fetchall()
    conn.close()

    return render_template("leaderboard.html", scores=results)

# ----------------------------
# LOGIQUE
# ----------------------------

def check_word(guess, word):
    result = []

    for i in range(len(word)):
        if guess[i] == word[i]:
            result.append("correct")
        elif guess[i] in word:
            result.append("present")
        else:
            result.append("absent")

    return result

def calculate_score(time_seconds, attempts):
    score = 1000
    score -= time_seconds * 2
    score -= attempts * 50
    return max(score, 0)

def save_score():
    if "username" not in session or session["start_time"] is None:
        return

    total_time = int(time.time() - session["start_time"])
    score = calculate_score(total_time, session["attempts"])

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO scores (username, score, time, attempts, date)
        VALUES (?, ?, ?, ?, ?)
    """, (
        session["username"],
        score,
        total_time,
        session["attempts"],
        datetime.now().strftime("%Y-%m-%d")
    ))

    conn.commit()
    conn.close()

if __name__ == "__main__":
    app.run()