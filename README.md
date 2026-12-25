# 🤖 ResumAI – Full-Stack AI Career Assistant

An AI-powered full-stack web application that analyzes resumes against job descriptions, generates match scores, identifies missing skills, and prepares users with an AI Mock Interviewer.

---

## ✨ Features

- **User Authentication:** Secure signup/login using Flask-Login and MySQL with hashed passwords.
- **Resume Analysis:** Upload a PDF resume and paste a job description to get Match Score (0–100%), Missing Skills, Areas to Improve, and Top Interview Questions.
- **AI Mock Interviewer:** 2-minute timer per question, voice-to-text input, and automated AI evaluation with score, feedback, and ideal answer.
- **Live Dashboard:** Visual KPIs and analytics with purple Glassmorphism UI.
- **PDF Report:** Download a detailed analysis report.
- **Database:** MySQL stores user accounts and session data.

---

## 🛠️ Tech Stack

| Layer | Technologies |
|---|---|
| **Backend** | Python, Flask, Flask-Login, Flask-SQLAlchemy |
| **Database** | MySQL, PyMySQL |
| **AI/LLM** | LangChain, Groq API (Llama/GPT-OSS), JSONOutputParser |
| **PDF Parsing** | pypdf |
| **PDF Generation** | ReportLab |
| **Frontend** | HTML, CSS (Glassmorphism), JavaScript |
| **Tools** | Git, GitHub, VS Code |

---

## ⚙️ How It Works

1. User signs up / logs in using MySQL authentication.
2. User uploads a PDF resume and pastes a Job Description.
3. Backend extracts text using `pypdf` and sends it to the LLM with a strict prompt.
4. LLM returns structured JSON: `match_score`, `missing_skills`, `improvements`, `interview_questions`.
5. Results are stored in session and shown on the dashboard.
6. User can start a Mock Interview: AI asks questions, evaluates answers in JSON, and gives final feedback.
7. User can download a PDF report of the analysis.

---

## 🚀 How to Run

1. Clone the repository:
   `git clone https://github.com/hridyanshii-jain/resumai.git` then `cd resumai`
2. Create and activate virtual environment:
   `python -m venv .venv` then on Windows `.venv\Scripts\activate` or Mac/Linux `source .venv/bin/activate`
3. Install dependencies:
   `pip install -r requirements.txt`
4. Create a `.env` file with:
   `GROQ_API_KEY=your_groq_api_key`
   `DB_USER=root`
   `DB_PASSWORD=your_mysql_password`
   `DB_HOST=localhost`
   `DB_NAME=resume_analyzer`
   `DB_PORT=3306`
5. Create MySQL database:
   `CREATE DATABASE resume_analyzer;`
6. Run the application:
   `python app.py`
7. Open in browser:
   `http://127.0.0.1:5002`

---

## 📁 Project Structure

``` text
resumai/
├── app.py
├── templates/ (welcome.html, login.html, signup.html, index.html, dashboard.html, mock_interview.html, interview_summary.html)
├── static/ (robot.png)
├── requirements.txt
├── Procfile
└── .gitignore

```

---

## 🔮 Future Improvements

- **Dockerization:** Containerize the Flask application for consistent deployment across environments.
- **Cloud Deployment:** Deploy the app on Render with a Railway MySQL database, or on Hugging Face Spaces.
- **RAGAS Evaluation:** Add automated evaluation metrics for AI response faithfulness and relevancy.
- **OCR Support:** Integrate Tesseract OCR to parse scanned or image-based PDF resumes.
- **Multi-language Support:** Analyze resumes and job descriptions in multiple languages.
- **User History:** Persist analysis results in MySQL so users can revisit past reports.
- **Advanced Analytics:** Add charts for skill gap trends and improvement suggestions over time.

---

## 👩‍💻 Author

**Hridyanshi Jain**  
Junior AI/ML Developer | Data Analyst  
- GitHub: [github.com/hridyanshii-jain](https://github.com/hridyanshii-jain)
- LinkedIn: [linkedin.com/in/hridyanshii-jain](https://linkedin.com/in/hridyanshii-jain)

---
