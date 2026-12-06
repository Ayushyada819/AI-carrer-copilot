def dashboard():

    for para in doc.paragraphs:
        text += para.text + '\n'
    resume_text = text
    except Exception as e:
result = {"error:" f"Docx error :{str(e)}"}

if resume_text and user_goal:
    try:
        result = analyze_resume(resume_text, user_goal)

#save to db 

db = sessionLocal()
user = db.query(models.user).filter_by(email= sessional["user"])

report = models.report(
    user_id = user.id,
    resume_text= resume_text,
    results = json.dumps(result)
)

db.add(report)
db.commit()

except Exception as e:
result = {"error":f"AI error:{str(e)}"}

return render_template("dashboard.html",
                       user=session["user"],
                       result=result)

#history
@app.route("/history")
def history():
    if "user" not in session:
        return redirect("/login")

    db = SessionLocal()
    user = db.query(models.User).filter_by(email=session["user"]).first()

    reports = db.query(models.Report).filter_by(user_id=user.id).all()

    #convert JSON string > dict
    parsed_reports = []
    for report in reports:
        try:
            parsed_results = json.loads(report.results)

            pasred_report.append({
                "resume":r.resume_text,
                "results":parsed_results
            })

            return render_template("history.html", reports=parsed_reports)







          #logout route
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")    

if __name__ == "__main__":
    app.run(debug=True)
