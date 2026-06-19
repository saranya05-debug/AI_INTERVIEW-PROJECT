import os
from flask import Flask, render_template, request, redirect, url_for, session
from PyPDF2 import PdfReader

app = Flask(__name__)
app.secret_key = "secretkey"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "resumes")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Store temporary data
resume_text_global = ""
found_skills_global = []


@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        session["name"] = request.form["name"]
        session["email"] = request.form["email"]
        return redirect("/upload")
    return render_template("login.html")


@app.route("/upload", methods=["GET", "POST"])
def upload():
    global resume_text_global, found_skills_global

    if request.method == "POST":
        file = request.files["resume"]

        filepath = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(filepath)

        # Read PDF
        reader = PdfReader(filepath)
        text = ""

        for page in reader.pages:
            if page.extract_text():
                text += page.extract_text()

        resume_text_global = text

        # Skills extraction
        skills = [
            "python", "java", "sql",
            "machine learning", "html",
            "css", "flask", "django"
        ]

        found_skills_global = [
            skill for skill in skills if skill in text.lower()
        ]

        return redirect("/interview")

    return render_template("upload.html")


@app.route("/interview", methods=["GET", "POST"])
def interview():

    questions = {
        "python": "What is Python?",
        "sql": "What is SQL?",
        "machine learning": "Explain Machine Learning"
    }

    if request.method == "POST":

        answer1 = request.form.get("q1", "")
        answer2 = request.form.get("q2", "")
        answer3 = request.form.get("q3", "")

        score = 0

        answers = [answer1, answer2, answer3]

        for ans in answers:
            if len(ans) > 20:
                score += 30

        session["score"] = score

        return redirect("/report")

    return render_template("interview.html", questions=questions)


@app.route("/report")
def report():

    score = session.get("score", 0)

    if score >= 80:
        feedback = "Excellent Performance"
    elif score >= 50:
        feedback = "Good Performance"
    else:
        feedback = "Need Improvement"

    return render_template("report.html", score=score, feedback=feedback)


if __name__ == "__main__":
    app.run(debug=True)