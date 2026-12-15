from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session, send_file
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from pypdf import PdfReader
import os
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from dotenv import load_dotenv
import io
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


load_dotenv(override=True)

app = Flask(__name__)
app.secret_key = "super_secret_key_123"

# ---------------------------------------------------------
# MySQL Database Setup
# ---------------------------------------------------------
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_NAME = os.getenv("DB_NAME")

DB_PORT = os.getenv("DB_PORT", "3306")
app.config['SQLALCHEMY_DATABASE_URI'] = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)

with app.app_context():
    db.create_all()

# Login Manager
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ---------------------------------------------------------
# AI Setup
# ---------------------------------------------------------
llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.2, api_key=os.getenv("GROQ_API_KEY"))

# ---------------------------------------------------------
# Routes (Pages & Auth)
# ---------------------------------------------------------
@app.route('/')
def welcome():
    return render_template('welcome.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        if user:
            flash('Email already exists.', 'error')
            return redirect(url_for('signup'))
        
        new_user = User(email=email, password=generate_password_hash(password, method='pbkdf2:sha256'))
        db.session.add(new_user)
        db.session.commit()
        flash('Account created! Please login.', 'success')
        return redirect(url_for('login'))
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('analyzer'))
        else:
            flash('Invalid email or password.', 'error')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('welcome'))

@app.route('/analyzer')
@login_required
def analyzer():
    return render_template('index.html')

# ---------------------------------------------------------
# API Route (Resume Analysis)
# ---------------------------------------------------------
@app.route('/analyze', methods=['POST'])
@login_required
def analyze_resume():
    try:
        if 'resume' not in request.files:
            return jsonify({"error": "No resume file uploaded"}), 400
            
        file = request.files['resume']
        job_description = request.form.get('job_description', '')

        if file.filename == '':
            return jsonify({"error": "No file selected"}), 400

        pdf_reader = PdfReader(file)
        resume_text = ""
        for page in pdf_reader.pages:
            resume_text += page.extract_text()

        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert HR Manager and ATS. Analyze the resume against the job description. 
            Return strictly valid JSON with keys: "match_score" (int), "missing_skills" (list), "improvements" (list), "interview_questions" (list)."""),
            ("human", "Job Description: \n{job_description} \n\n Resume: \n{resume_text}")
        ])

        chain = prompt | llm | JsonOutputParser()
        result = chain.invoke({"job_description": job_description, "resume_text": resume_text})
        
        session['analysis_result'] = result
        session['resume_text'] = resume_text
        session['job_description'] = job_description
        session['interview_history'] = []
        
        return jsonify({"success": True, "redirect": url_for('dashboard')})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ---------------------------------------------------------
# Dashboard Routes
# ---------------------------------------------------------
@app.route('/dashboard')
@login_required
def dashboard():
    result = session.get('analysis_result')
    if not result:
        return redirect(url_for('analyzer'))
    return render_template('dashboard.html', result=result)

@app.route('/download-report')
@login_required
def download_report():
    result = session.get('analysis_result')
    if not result:
        return redirect(url_for('analyzer'))

    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    p.setFont("Helvetica-Bold", 20)
    p.drawString(100, 750, "ResumAI - Analysis Report")
    p.setFont("Helvetica", 14)
    p.drawString(100, 710, f"Match Score: {result['match_score']}%")
    
    p.setFont("Helvetica-Bold", 12)
    p.drawString(100, 670, "Missing Skills:")
    p.setFont("Helvetica", 11)
    y = 650
    for skill in result['missing_skills']:
        p.drawString(120, y, f"- {skill}")
        y -= 20

    y -= 20
    p.setFont("Helvetica-Bold", 12)
    p.drawString(100, y, "Areas to Improve:")
    p.setFont("Helvetica", 11)
    y -= 20
    for imp in result['improvements']:
        words = imp.split()
        line = ""
        for word in words:
            if p.stringWidth(line + word, "Helvetica", 11) < 400:
                line += word + " "
            else:
                p.drawString(120, y, f"- {line}")
                y -= 20
                line = word + " "
        p.drawString(120, y, f"- {line}")
        y -= 25

    p.showPage()
    p.save()
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name="ResumAI_Report.pdf", mimetype='application/pdf')

# ---------------------------------------------------------
# Mock Interview Routes
# ---------------------------------------------------------
@app.route('/mock-interview', methods=['GET'])
@login_required
def mock_interview():
    all_questions = session.get('analysis_result', {}).get('interview_questions', [])
    questions = all_questions[:4] 
    
    if not questions:
        questions = ["Tell me about yourself.", "Explain your most challenging project."]
    
    session['interview_history'] = [] 
    return render_template('mock_interview.html', questions=questions)

@app.route('/evaluate-answer', methods=['POST'])
@login_required
def evaluate_answer():
    try:
        data = request.json
        question = data.get('question')
        answer = data.get('answer')

        if not answer or len(answer) < 5:
            return jsonify({"error": "Answer is too short."}), 400

                # Naya aur behtar Prompt
              # Naya aur strict Prompt
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a strict technical interviewer. 
            You must return your evaluation strictly as a valid JSON object.
            
            The JSON must have EXACTLY these keys:
            "score": (integer between 1 and 10),
            "feedback": (string, 2-3 sentences of constructive feedback),
            "ideal_answer": (string, short model answer in max 3 sentences).
            
            Do NOT wrap the JSON in markdown blocks (like ```json). 
            Do NOT add any extra text before or after the JSON.
            Do NOT use markdown formatting like ** inside the strings.
            Just output the raw JSON object."""),
            ("human", "Question: {question} \n\n Candidate's Answer: {answer}")
        ])
        chain = prompt | llm | JsonOutputParser()
        result = chain.invoke({"question": question, "answer": answer})
        
        history = session.get('interview_history', [])
        history.append({
            "question": question,
            "answer": answer,
            "score": result['score'],
            "feedback": result['feedback'],
            "ideal_answer": result['ideal_answer']
        })
        session['interview_history'] = history
        
        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/finish-interview')
@login_required
def finish_interview():
    return redirect(url_for('interview_summary'))

@app.route('/interview-summary')
@login_required
def interview_summary():
    history = session.get('interview_history', [])
    
    
    total_score = sum(item['score'] for item in history)
    avg_score = round(total_score / len(history), 1) if history else 0
    
    return render_template('interview_summary.html', history=history, avg_score=avg_score)

@app.route('/reset-interview')
@login_required
def reset_interview():
    session['interview_history'] = []
    return redirect(url_for('mock_interview'))

if __name__ == '__main__':
    app.run(debug=True, port=5002)