# 🤖 ResumAI – Full-Stack AI Career Assistant

An AI-powered full-stack web application that analyzes resumes against job descriptions, generates match scores, identifies missing skills, and prepares users with an AI Mock Interviewer.

---

## ✨ Features

- **User Authentication:** Secure signup/login using Flask-Login and MySQL with hashed passwords.
- **Resume Analysis:** Upload a PDF resume and paste a job description to get:
  - Match Score (0–100%)
  - Missing Skills
  - Areas to Improve
  - Top Interview Questions
- **AI Mock Interviewer:** 
  - 2-minute timer per question
  - Voice-to-text answer input
  - Automated AI evaluation with score, feedback, and ideal answer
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

1. User signs up / logs in (MySQL authentication).
2. User uploads a PDF resume and pastes a Job Description.
3. Backend extracts text with `pypdf` and sends it to the LLM with a strict prompt.
4. LLM returns structured JSON: `match_score`, `missing_skills`, `improvements`, `interview_questions`.
5. Results are stored in session and shown on the dashboard.
6. User can start a Mock Interview: AI asks questions, evaluates answers in JSON, and gives final feedback.
7. User can download a PDF report of the analysis.

---

## 🚀 How to Run

1. Clone the repo:
   ```bash
   git clone https://github.com/hridyanshii-jain/resumai.git
   cd resumai
