from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
import random
from datetime import datetime
from difflib import SequenceMatcher

app = Flask(__name__)
app.secret_key = "secret"

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
db = SQLAlchemy(app)

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

correct_answers = {

    "Tell me about yourself":
    "I am a computer engineering student passionate about programming and software development.",

    "What are your strengths?":
    "My strengths are leadership teamwork communication and problem solving.",

    "Why should we hire you?":
    "I am hardworking quick learner motivated and capable of contributing to company growth.",

    "Explain your final year project":
    "My project is an AI Interview Simulator developed using Python Flask SQLite HTML CSS Bootstrap and JavaScript.",

    "What is Python?":
    "Python is a high level interpreted programming language used for web development AI automation and data science.",

    "Where do you see yourself in 5 years?":
    "I see myself as a successful software engineer with strong technical and leadership skills."
}

# ---------------- KEYWORDS ----------------
keywords = {
    "python": 3,
    "flask": 3,
    "database": 3,
    "project": 3,
    "developer": 2,
    "programming": 2,
    "coding": 2,
    "software": 2,
    "engineering": 2,
    "leadership": 2,
    "communication": 2,
    "teamwork": 2,
    "problem": 2,
    "solution": 2,
    "confidence": 2,
    "skills": 2,
    "technical": 2,
    "learning": 2,
    "career": 2,
    "growth": 1,
    "hardworking": 1,
    "motivated": 1,
    "creative": 1,
    "future": 1
}

# ---------------- DATABASE MODEL ----------------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100))
    password = db.Column(db.String(100))


class Result(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100))
    score = db.Column(db.Integer)


class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    question = db.Column(db.String(500))
    answer = db.Column(db.String(2000))


# ---------------- HOME ----------------
@app.route("/")
def home():
    return redirect("/login")


# ---------------- REGISTER ----------------
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        new_user = User(
            username=username,
            password=password
        )

        db.session.add(new_user)
        db.session.commit()

        return render_template(
            "login.html",
            success="Registered Successfully 🎉 Please login"
        )

    return render_template("register.html")


# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        user = User.query.filter_by(username=username).first()

        if user and user.password == password:

            session["user"] = username

            return redirect("/dashboard")

        else:

            return render_template(
                "login.html",
                error="Invalid Username or Password ❌"
            )

    return render_template("login.html")


# ---------------- ADMIN LOGIN ----------------
@app.route("/admin", methods=["GET", "POST"])
def admin():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:

            session["admin"] = True

            return redirect("/admin/dashboard")

        else:

            return "Invalid Admin Credentials ❌"

    return render_template("admin_login.html")


# ---------------- ADMIN DASHBOARD ----------------
@app.route("/admin/dashboard")
def admin_dashboard():

    if "admin" not in session:
        return redirect("/admin")

    users = User.query.all()
    results = Result.query.all()
    questions = Question.query.all()

    return render_template(
        "admin_dashboard.html",
        users=users,
        results=results,
        questions=questions
    )


# ---------------- ADD QUESTION ----------------
@app.route("/add_question", methods=["POST"])
def add_question():

    if "admin" not in session:
        return redirect("/admin")

    question_text = request.form.get("question")
    answer_text = request.form.get("answer")

    if not question_text or not answer_text:
        return redirect("/admin/dashboard")

    new_question = Question(
        question=question_text,
        answer=answer_text
    )

    db.session.add(new_question)
    db.session.commit()

    return redirect("/admin/dashboard")


# ---------------- DELETE QUESTION ----------------
@app.route("/delete_question/<int:id>")
def delete_question(id):

    if "admin" not in session:
        return redirect("/admin")

    question = Question.query.get(id)

    if question:

        db.session.delete(question)
        db.session.commit()

    return redirect("/admin/dashboard")


# ---------------- ADMIN LOGOUT ----------------
@app.route("/admin_logout")
def admin_logout():

    session.pop("admin", None)

    return redirect("/login")


# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():

    if "user" in session:

        hour = datetime.now().hour

        if hour < 12:
            greeting = "Good Morning ☀️"

        elif hour < 18:
            greeting = "Good Afternoon 🌤️"

        else:
            greeting = "Good Evening 🌙"

        return render_template(
            "dashboard.html",
            user=session["user"],
            greeting=greeting
        )

    return redirect("/login")


# ---------------- INTERVIEW ----------------
@app.route("/interview")
def interview():

    if "user" not in session:
        return redirect("/login")

    all_questions = Question.query.all()

    if not all_questions:
        return "No Questions Added By Admin"

    selected_question = random.choice(all_questions)

    return render_template(
        "interview.html",
        question=selected_question.question,
        correct_answer=selected_question.answer
    )


# ---------------- SUBMIT ANSWER ----------------
@app.route("/submit", methods=["POST"])
def submit():

    if "user" not in session:
        return redirect("/login")

    answer = request.form.get("answer", "")
    correct_answer = request.form.get("correct_answer", "")

    answer_lower = answer.lower()

    score = 0
    matched_keywords = []

    # Keyword Score
    for word, points in keywords.items():

        if word in answer_lower:

            score += points
            matched_keywords.append(word)

    # Word Count Score
    word_count = len(answer.split())

    if word_count >= 40:
        score += 2

    elif word_count >= 20:
        score += 1

    # Sentence Quality
    if "." in answer or "," in answer:
        score += 1

    # Confidence Words
    confidence_words = [
        "confident",
        "leadership",
        "communication",
        "motivated",
        "creative",
        "developer",
        "engineer",
        "teamwork",
        "technical",
        "skills",
        "learning",
        "career",
        "future",
        "python",
        "flask",
        "sqlite",
        "html",
        "css",
        "bootstrap",
        "javascript",
        "interview",
        "feedback",
        "project",
        "software"

]
    

    confidence_score = 0

    for word in confidence_words:

        if word in answer_lower:
            confidence_score += 1

    # Similarity Checking
    similarity = SequenceMatcher(
        None,
        answer_lower,
        correct_answer.lower()
    ).ratio()

    if similarity >= 0.8:
        score += 10

    elif similarity >= 0.6:
        score += 7

    elif similarity >= 0.4:
        score += 4

    elif similarity >= 0.2:
        score += 2

    # Wrong Answer Detection
    if len(matched_keywords) <= 2 and similarity < 0.2:
        score = min(score, 2)

    elif len(matched_keywords) <= 5 and similarity < 0.4:
        score = min(score, 5)

    # Maximum Score
    if score > 20:
        score = 20

    # Feedback
    if score >= 15:

        feedback = "Excellent Professional Answer 🔥"
        level = "Advanced"

    elif score >= 8:

        feedback = "Good Answer 👍"
        level = "Intermediate"

    else:

        feedback = "Answer Needs Improvement ❌"
        level = "Beginner"

    # Save Result
    new_result = Result(
        username=session["user"],
        score=score
    )

    db.session.add(new_result)
    db.session.commit()

    return render_template(
        "result.html",
        score=score,
        feedback=feedback,
        level=level,
        word_count=word_count,
        matched_keywords=matched_keywords,
        confidence_score=confidence_score
    )


# ---------------- USER LOGOUT ----------------
@app.route("/logout")
def logout():

    session.pop("user", None)

    return redirect("/login")


# ---------------- HISTORY ----------------
@app.route("/history")
def history():

    if "user" not in session:
        return redirect("/login")

    results = Result.query.filter_by(
        username=session["user"]
    ).all()

    total = sum(r.score for r in results)
    count = len(results)

    avg = total / count if count > 0 else 0

    return render_template(
        "history.html",
        results=results,
        avg=avg
    )


# ---------------- RUN ----------------
if __name__ == "__main__":

    with app.app_context():
        db.create_all()

    app.run(debug=True)