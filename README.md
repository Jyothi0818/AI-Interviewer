# AI Interviewer 🎤

An interactive, web-based interview preparation platform built using Python and Streamlit. It simulates different interview rounds, evaluates candidate answers, tracks performance, and provides personalized improvement suggestions.

## 🚀 Live Application

[Try AI Interviewer](https://ai-interviewe-mnwr4a5fpkosjqbwyxi7bh.streamlit.app/)

## 📌 Project Overview

AI Interviewer helps students and job seekers prepare for private-sector and government-sector interviews through simulated interview sessions.

Candidates can answer questions using text or voice, receive automated feedback and scores, review previous interview attempts, and identify areas for improvement.

The platform also includes an administrator dashboard for monitoring interview performance.

## ✨ Features

### 1. User Authentication
- Candidate registration and login.
- Secure authentication using Supabase.
- Individual candidate accounts.

### 2. Interview Practice
- HR interview round.
- Technical interview round.
- Aptitude interview round.
- Programming language selection: Python, C, Java, and C++.
- Language-specific technical questions.
- Dynamic technical follow-up questions.

### 3. Government Job Preparation
- UPSC / APPSC.
- Railway RRB.
- Banking.
- SSC.
- PSU.
- State Government.
- Mock interview practice.
- Written multiple-choice question practice.
- Combined practice mode.

### 4. Answer Evaluation
- Text-based and voice-based answer submission.
- Speech-to-text conversion.
- Automated answer evaluation.
- Rule-based keyword and synonym matching.
- Semantic similarity-based evaluation.
- Scores and feedback for submitted answers.

### 5. Performance Analysis
- Round-wise performance.
- Question-wise scores.
- Overall interview score.
- Personalized improvement recommendations.
- Downloadable interview reports.

### 6. Candidate Profile and History
- Candidate profile management.
- Saved interview history.
- Previous interview reports.
- Interview dates displayed in Indian Standard Time (IST).

### 7. Admin Dashboard
- Total interview statistics.
- Candidates with interviews.
- Average interview score.
- Job-category performance chart.
- Candidate-wise performance records.
- Search and filter interview records.
- Download candidate interview reports.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Web application interface |
| Supabase | Authentication and database |
| Sentence Transformers | Semantic similarity evaluation |
| Streamlit Mic Recorder | Voice recording |
| Speech-to-Text | Voice answer transcription |
| Regular Expressions | Text processing |
| Git and GitHub | Version control and source code management |
| Streamlit Community Cloud | Application deployment |

## 📂 Project Structure

```text
AI_Interviewer/
│
├── app.py
├── questions.py
├── evaluator.py
├── requirements.txt
├── README.md
├── .gitignore
│
└── .streamlit/
    └── secrets.toml
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Jyothi0818/AI-Interviewer.git
```

### 2. Open the Project Folder

```bash
cd AI-Interviewer
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Supabase Credentials

Create a `.streamlit/secrets.toml` file and add your own Supabase project credentials:

```toml
SUPABASE_URL = "your_supabase_project_url"
SUPABASE_KEY = "your_supabase_publishable_key"
```

Never upload actual credentials to GitHub.

### 5. Run the Application

```bash
streamlit run app.py
```

### 6. Open the Application

Open the local URL displayed in your terminal.

## 🔄 Application Workflow

1. Candidate registers or logs in.
2. Candidate selects an interview category.
3. Candidate starts an interview.
4. The application displays interview questions.
5. Candidate submits text or voice answers.
6. The evaluator analyzes the answers.
7. Scores and feedback are generated.
8. Interview results are saved to Supabase.
9. Candidates can review their interview history.
10. Administrators can monitor overall performance through the Admin Dashboard.

## 🎯 Expected Outcome

The application provides an interactive interview preparation environment where candidates can practice different types of interviews, receive automated feedback, monitor their progress, and improve their interview readiness.

## 🔮 Future Enhancements

- Multilingual interview support.
- More advanced answer evaluation.
- Expanded government examination question banks.
- Additional performance analytics.
- Improved interview personalization.

## 👩‍💻 Project Information

**Project Name:** AI Interviewer

**Project Type:** Academic / Personal Project

**Domain:** Python, Artificial Intelligence and Web Application Development

**Deployment:** Streamlit Community Cloud

**Source Code:** [GitHub Repository](https://github.com/Jyothi0818/AI-Interviewer)
