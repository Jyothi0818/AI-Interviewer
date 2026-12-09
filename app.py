import streamlit as st
import random
import re

from streamlit_mic_recorder import speech_to_text
from questions import (
    QUESTION_BANK,
    LANGUAGE_QUESTION_BANK,
    FOLLOW_UP_QUESTIONS,
)
from evaluator import evaluate_answer


st.set_page_config(
    page_title="AI Interviewer",
    page_icon="🎤",
    layout="centered",
)

st.title("🎤 AI Interviewer")
st.caption("Practice interviews. Improve your answers. Build confidence.")


def detect_language(answer):
    """Identify the programming language mentioned by the candidate."""
    patterns = {
        "C++": r"(?<![A-Za-z0-9_])C\+\+(?![A-Za-z0-9_])",
        "Python": r"\bPython\b",
        "Java": r"\bJava\b",
        "C": r"(?<![A-Za-z0-9_])C(?![A-Za-z0-9_])",
    }

    matches = []
    for language, pattern in patterns.items():
        match = re.search(pattern, answer, re.IGNORECASE)
        if match:
            matches.append((match.start(), language))

    if matches:
        # If C++ and C begin at the same position, C++ is listed first.
        matches.sort(key=lambda item: item[0])
        return matches[0][1]

    return None


def detect_follow_up(answer, language):
    """Choose one relevant follow-up question based on the answer."""
    answer = answer.lower()

    topic_keywords = {
        "Python": {
            "list": ["list", "append", "tuple", "mutable"],
            "oops": [
                "oops", "inheritance", "polymorphism",
                "encapsulation", "abstraction",
            ],
            "dictionary": ["dictionary", "dict", "key", "value"],
            "function": ["function", "parameter", "argument", "def"],
        },
        "C": {
            "pointer": ["pointer", "address", "dereference"],
            "array": ["array", "index", "elements"],
            "function": ["function", "prototype", "parameter"],
        },
        "Java": {
            "jvm": ["jvm", "bytecode", "virtual machine"],
            "inheritance": ["inheritance", "extends", "parent class"],
            "exception": ["exception", "try", "catch", "finally"],
        },
        "C++": {
            "constructor": ["constructor", "parameterized", "initialize"],
            "inheritance": ["inheritance", "parent class", "child class"],
            "pointer": ["pointer", "nullptr", "null pointer"],
        },
    }

    topics = topic_keywords.get(language, {})
    for topic, keywords in topics.items():
        if any(keyword in answer for keyword in keywords):
            available = FOLLOW_UP_QUESTIONS.get(language, {}).get(topic, [])
            if available:
                return random.choice(available)

    return None


# Initialize session state
defaults = {
    "active": False,
    "completed": False,
    "questions": [],
    "results": [],
    "current": 0,
    "candidate": "",
    "education": "",
    "mode": "Text",
    "language": "",
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# Sidebar
with st.sidebar:
    st.header("About")
    st.write("Practice complete mock interviews.")
    st.write("HR, Technical and Aptitude rounds.")
    st.write("Answer using text or voice.")
    st.divider()
    st.caption("AI Interviewer - Beginner Project")


# Start page
if not st.session_state.active and not st.session_state.completed:
    st.subheader("Start Your Interview")

    name = st.text_input("Candidate Name")
    education = st.text_input("Qualification")

    mode = st.radio(
        "Answer Mode",
        ["Text", "Voice", "Both"],
        horizontal=True,
    )

    if st.button("Start Interview", type="primary"):
        if not name.strip():
            st.warning("Please enter your name.")
        else:
            # Clear old answer and transcript widget values
            for key in list(st.session_state.keys()):
                if key.startswith("answer_") or key.startswith("last_transcript_"):
                    del st.session_state[key]

            st.session_state.candidate = name.strip()
            st.session_state.education = education.strip()
            st.session_state.mode = mode
            st.session_state.language = ""

            # Select HR questions
            hr_questions = random.sample(
                QUESTION_BANK["HR"],
                min(5, len(QUESTION_BANK["HR"])),
            )

            interview_questions = []
            for question_data in hr_questions:
                interview_questions.append({
                    **question_data,
                    "round": "HR",
                    "type": "normal",
                })

            # Ask which programming language the candidate knows
            interview_questions.append({
                "question": (
                    "Which programming language are you comfortable with: "
                    "Python, C, Java or C++?"
                ),
                "keywords": [],
                "sample": (
                    "The candidate should identify their preferred "
                    "programming language."
                ),
                "round": "Technical",
                "type": "language",
            })

            # Select aptitude questions
            aptitude_questions = random.sample(
                QUESTION_BANK["Aptitude"],
                min(5, len(QUESTION_BANK["Aptitude"])),
            )

            for question_data in aptitude_questions:
                interview_questions.append({
                    **question_data,
                    "round": "Aptitude",
                    "type": "normal",
                })

            st.session_state.questions = interview_questions
            st.session_state.results = []
            st.session_state.current = 0
            st.session_state.completed = False
            st.session_state.active = True
            st.rerun()


# Interview page
if st.session_state.active:
    current = st.session_state.current
    questions = st.session_state.questions
    question = questions[current]

    st.divider()
    st.subheader(f"Question {current + 1} of {len(questions)}")
    st.progress((current + 1) / len(questions))
    st.markdown(f"**Round: {question['round']}**")
    st.info(question["question"])

    # Voice input
    transcript = ""
    if st.session_state.mode in ["Voice", "Both"]:
        st.write("🎙️ Speak your answer")
        transcript = speech_to_text(
            language="en",
            use_container_width=True,
            just_once=True,
            key=f"speech_{current}",
        )

    answer_key = f"answer_{current}"

    # Put the voice transcript into the text box when using Both mode
    if transcript and transcript.strip():
        transcript_key = f"last_transcript_{current}"
        if st.session_state.get(transcript_key) != transcript:
            st.session_state[answer_key] = transcript
            st.session_state[transcript_key] = transcript

    answer = ""
    if st.session_state.mode in ["Text", "Both"]:
        answer = st.text_area(
            "Type your answer",
            height=150,
            key=answer_key,
        )
    else:
        answer = transcript or ""

    st.caption("Take your time and explain your answer clearly.")

    if st.button("Submit Answer", type="primary"):
        if not answer or not answer.strip():
            st.warning("Please provide an answer first.")

        else:
            # Special handling for the programming-language question
            if question["type"] == "language":
                selected_language = detect_language(answer)

                if selected_language is None:
                    st.warning(
                        "Please mention Python, C, Java or C++ clearly."
                    )
                else:
                    st.session_state.language = selected_language

                    language_questions = random.sample(
                        LANGUAGE_QUESTION_BANK[selected_language],
                        min(
                            5,
                            len(LANGUAGE_QUESTION_BANK[selected_language]),
                        ),
                    )

                    technical_questions = []
                    for question_data in language_questions:
                        technical_questions.append({
                            **question_data,
                            "round": "Technical",
                            "type": "normal",
                        })

                    # Insert language-specific questions after language selection
                    st.session_state.questions[
                        current + 1:current + 1
                    ] = technical_questions

                    st.session_state.current += 1
                    st.rerun()

            else:
                evaluation = evaluate_answer(answer, question)

                st.session_state.results.append({
                    "question": question["question"],
                    "answer": answer,
                    "score": evaluation["score"],
                    "feedback": evaluation["feedback"],
                    "matched": evaluation["matched"],
                    "missing": evaluation["missing"],
                    "sample": question["sample"],
                    "round": question["round"],
                })

                # Only original technical questions can trigger follow-ups.
                follow_up = None
                if (
                    question["round"] == "Technical"
                    and not question.get("is_follow_up", False)
                ):
                    follow_up = detect_follow_up(
                        answer,
                        st.session_state.language,
                    )

                if follow_up:
                    follow_up_question = {
                        **follow_up,
                        "round": "Technical",
                        "type": "normal",
                        "is_follow_up": True,
                    }

                    # Do not insert the same follow-up question twice.
                    existing_questions = [
                        item.get("question")
                        for item in st.session_state.questions
                    ]

                    if follow_up_question.get("question") not in existing_questions:
                        st.session_state.questions.insert(
                            current + 1,
                            follow_up_question,
                        )

                st.session_state.current += 1

                if st.session_state.current >= len(st.session_state.questions):
                    st.session_state.active = False
                    st.session_state.completed = True

                st.rerun()


# Final results page
if st.session_state.completed:
    st.divider()
    st.header("🏆 Interview Completed!")

    results = st.session_state.results

    if not results:
        st.warning("No interview answers were recorded.")
    else:
        average = round(
            sum(item["score"] for item in results) / len(results),
            1,
        )

        st.write(f"Candidate: {st.session_state.candidate}")
        st.write(f"Qualification: {st.session_state.education}")
        st.write(f"Comfortable Language: {st.session_state.language}")

        col1, col2 = st.columns(2)
        col1.metric("Overall Score", f"{average}/10")
        col2.metric("Questions Evaluated", len(results))

        # Calculate round-wise scores once
        round_scores = {}
        for round_name in ["HR", "Technical", "Aptitude"]:
            round_results = [
                item for item in results
                if item["round"] == round_name
            ]

            if round_results:
                round_scores[round_name] = round(
                    sum(item["score"] for item in round_results)
                    / len(round_results),
                    1,
                )

        st.subheader("Round-wise Performance")
        for round_name, round_score in round_scores.items():
            st.metric(f"{round_name} Score", f"{round_score}/10")

        # Overall performance category
        st.subheader("Performance Summary")
        if average >= 8:
            st.success("Excellent performance! 🌟")
        elif average >= 6:
            st.info("Good performance! 👍 Keep practising!")
        elif average >= 4:
            st.warning("Average performance. Revise your concepts.")
        else:
            st.error(
                "Needs improvement. Focus on your basics and practise more."
            )

        # Recommendations based on the weakest round
        st.subheader("📌 Improvement Recommendations")
        if round_scores:
            weakest_round = min(round_scores, key=round_scores.get)
            st.write(f"Your area for improvement is: **{weakest_round}**")

            recommendations = {
                "HR": (
                    "Practise self-introduction, strengths, weaknesses "
                    "and communication."
                ),
                "Technical": (
                    "Revise programming fundamentals, OOP concepts "
                    "and technical definitions."
                ),
                "Aptitude": (
                    "Practise percentages, averages, time and work, "
                    "and problem solving."
                ),
            }
            st.info(recommendations[weakest_round])

        # Question-wise results
        st.subheader("Question-wise Performance")
        for index, result in enumerate(results, 1):
            with st.expander(
                f"{result['round']} - Question {index}: {result['score']}/10"
            ):
                st.write("**Question:**", result["question"])
                st.write("**Your Answer:**", result["answer"])
                st.write("**Feedback:**", result["feedback"])

                st.write("**Matched concepts:**")
                st.write(", ".join(result["matched"]) or "None")

                st.write("**Missing concepts:**")
                st.write(", ".join(result["missing"]) or "None")

                st.write("**Suggested Answer:**")
                st.write(result["sample"])

        # Downloadable interview report
        report = f"""
AI INTERVIEWER REPORT

Candidate: {st.session_state.candidate}
Qualification: {st.session_state.education}
Comfortable Language: {st.session_state.language}

Overall Score: {average}/10

ROUND-WISE PERFORMANCE
"""

        for round_name, round_score in round_scores.items():
            report += f"\n{round_name} Score: {round_score}/10\n"

        report += "\nQUESTION-WISE RESULTS\n"

        for index, result in enumerate(results, 1):
            report += f"""

Round: {result['round']}
Question {index}: {result['question']}
Answer: {result['answer']}
Score: {result['score']}/10
Feedback: {result['feedback']}
Matched: {', '.join(result['matched'])}
Missing: {', '.join(result['missing'])}
Suggested Answer: {result['sample']}

"""

        st.download_button(
            "📥 Download Interview Report",
            data=report,
            file_name="interview_report.txt",
            mime="text/plain",
        )

    if st.button("Start New Interview"):
        st.session_state.active = False
        st.session_state.completed = False
        st.session_state.results = []
        st.session_state.questions = []
        st.session_state.current = 0
        st.session_state.language = ""

        # Clear previous answer widget values
        for key in list(st.session_state.keys()):
            if key.startswith("answer_") or key.startswith("last_transcript_"):
                del st.session_state[key]

        st.rerun()
