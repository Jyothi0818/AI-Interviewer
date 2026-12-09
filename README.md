# AI Interviewer 🎤

## Project Description
AI Interviewer is a Python-based web application developed using Streamlit. It simulates an interview process by asking questions from different rounds and evaluating the user's answers.

The application helps students practice interviews, improve their communication, and identify areas where they need improvement.

## Features
- HR, Technical, and Aptitude interview rounds.
- Voice-based and text-based answer submission.
- Programming language selection (Python, C, Java, and C++).
- Language-specific technical questions.
- Automatic answer evaluation and scoring.
- Dynamic technical follow-up questions.
- Round-wise and question-wise performance results.
- Personalized improvement recommendations.
- Downloadable interview report.

## Technologies Used
- Python
- Streamlit
- Streamlit Mic Recorder
- Speech-to-Text
- Regular Expressions

## Project Structure
```text
AI_Interviewer/
│
├── app.py
├── questions.py
├── evaluator.py
├── requirements.txt
└── README.md
```

## How to Run the Project

1. Install Python.
2. Open the project folder in VS Code.
3. Install the required packages:

```bash
pip install -r requirements.txt
```

4. Run the application:

```bash
streamlit run app.py
```

5. Open the local URL displayed in the terminal.

## Expected Outcome
The application conducts a simulated interview, evaluates submitted answers, displays performance results, and provides recommendations to help users improve their interview preparation.

## Project Type
Academic / Personal Project