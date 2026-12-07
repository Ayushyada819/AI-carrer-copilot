from flask import Flask, render_template, request, redirect, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from db import Base, engine, SessionLocal
import models
from Ai import analyze_resume, chat_with_ai
import PyPDF2
import docx
import json

app = Flask(__name__)
app.secret_key = "Ayush@25665"
Base.metadata.create_all(bind=engine)

@app.route("/")
def home():
    return redirect("/dashboard" if "user" in session else "/login")

@app.route("/signup", methods=["GET", "POST"])
def signup():
    db = SessionLocal()
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        if db.query(models.User).filter_by(email=email).first():
            flash("Account already exists. Please login.", "error")
            return redirect("/signup")
        db.add(models.User(email=email, password=generate_password_hash(password)))
        db.commit()
        flash("Account created! Please login.", "success")
        return redirect("/login")
    return render_template("signup.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    db = SessionLocal()
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        user = db.query(models.User).filter_by(email=email).first()
        if user and (check_password_hash(user.password, password) or user.password == password):
            session["user"] = user.email
            return redirect("/dashboard")
        flash("Invalid email or password.", "error")
        return redirect("/login")
    return render_template("login.html")

@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "user" not in session:
        return redirect("/login")
    if request.method == "POST":
        user_goal = request.form.get("role")
        target_company = request.form.get("target_company", "")
        job_desc = request.form.get("job_desc", "")
        provider = request.form.get("provider", "gemini")
        resume_text = request.form.get("resume")
        file = request.files.get("file")

        if file and file.filename != "":
            if file.filename.endswith(".pdf"):
                try:
                    reader = PyPDF2.PdfReader(file)
                    resume_text = "".join([page.extract_text() or "" for page in reader.pages])
                except Exception as e:
                    flash(f"PDF error: {str(e)}", "error")
                    return redirect("/dashboard")
            elif file.filename.endswith(".docx"):
                try:
                    doc = docx.Document(file)
                    resume_text = "\n".join([p.text for p in doc.paragraphs])
                except Exception as e:
                    flash(f"DOCX error: {str(e)}", "error")
                    return redirect("/dashboard")

        if resume_text and user_goal:
            try:
                session["last_resume"] = resume_text[:4000]
                session["last_role"] = user_goal
                session["last_company"] = target_company
                session["last_provider"] = provider
                result = analyze_resume(resume_text, user_goal, job_desc, provider, target_company)
                db = SessionLocal()
                user = db.query(models.User).filter_by(email=session["user"]).first()
                if user:
                    report = models.Report(user_id=user.id, resume_text=resume_text, result=json.dumps(result))
                    db.add(report)
                    db.commit()
                    return redirect(f"/report/{report.id}")
            except Exception as e:
                flash(f"AI Error: {str(e)}", "error")
                return redirect("/dashboard")
        else:
            flash("Please upload a file or paste your resume text.", "error")
            return redirect("/dashboard")

    return render_template("dashboard.html", user=session["user"])

@app.route("/report/<int:report_id>")
def view_report(report_id):
    if "user" not in session:
        return redirect("/login")
    db = SessionLocal()
    report = db.query(models.Report).filter_by(id=report_id).first()
    if not report:
        return redirect("/dashboard")
    parsed = json.loads(report.result)
    return render_template("report.html", result=parsed, role=session.get("last_role", "Target Role"), company=session.get("last_company", ""))

@app.route("/chat", methods=["POST"])
def chat():
    if "user" not in session:
        return jsonify({"reply": "Session expired. Please login again."})
    try:
        data = request.get_json()
        msg = data.get("message", "")
        resume_text = session.get("last_resume", "")
        role = session.get("last_role", "Software Engineer")
        provider = session.get("last_provider", "gemini")
        reply = chat_with_ai(resume_text, role, msg, provider)
        return jsonify({"reply": reply})
    except Exception as e:
        return jsonify({"reply": f"AI Error: {str(e)}"})

@app.route("/history")
def history():
    if "user" not in session:
        return redirect("/login")
    db = SessionLocal()
    user = db.query(models.User).filter_by(email=session["user"]).first()
    reports = db.query(models.Report).filter_by(user_id=user.id).order_by(models.Report.id.desc()).all() if user else []
    past_reports = []
    for r in reports:
        try:
            parsed = json.loads(r.result)
        except Exception:
            parsed = {}
        past_reports.append({"id": r.id, "resume": r.resume_text, "result": parsed})
    return render_template("history.html", reports=past_reports)


@app.route("/delete_report/<int:report_id>", methods=["POST"])
def delete_report(report_id):
    if "user" not in session:
        return redirect("/login")
    db = SessionLocal()
    user = db.query(models.User).filter_by(email=session["user"]).first()
    report = db.query(models.Report).filter_by(id=report_id, user_id=user.id).first() if user else None
    if report:
        db.delete(report)
        db.commit()
        flash("Report deleted successfully.", "success")
    return redirect("/history")

@app.route("/clear_history", methods=["POST"])
def clear_history():
    if "user" not in session:
        return redirect("/login")
    db = SessionLocal()
    user = db.query(models.User).filter_by(email=session["user"]).first()
    if user:
        db.query(models.Report).filter_by(user_id=user.id).delete()
        db.commit()
        flash("All history cleared successfully.", "success")
    return redirect("/history")

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")

@app.route('/google26d901879b7be086.html')
def google_verify():
    return 'google-site-verification: google26d901879b7be086.html'

@app.route('/robots.txt')
def robots():
    return "User-agent: *\nAllow: /\nSitemap: https://onrender.com", 200, {'Content-Type': 'text/plain'}

@app.route('/sitemap.xml')
def sitemap():
    xml = '''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://sitemaps.org">
  <url><loc>https://onrender.com</loc></url>
  <url><loc>https://onrender.com</loc></url>
  <url><loc>https://onrender.com</loc></url>
</urlset>'''
    return xml, 200, {'Content-Type': 'application/xml'}


@app.errorhandler(Exception)
def handle_exception(e):
    return f'<div style="background:#0f172a;color:#fca5a5;padding:30px;font-family:sans-serif;"><h2>⚠️ Application Error</h2><p>{str(e)}</p><a href="/dashboard" style="color:#38bdf8;">← Back to Dashboard</a></div>', 500

if __name__ == "__main__":
    app.run(debug=True)


