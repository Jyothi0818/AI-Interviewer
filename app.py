import streamlit as st
import random
import re
from supabase import create_client
from datetime import datetime
from zoneinfo import ZoneInfo

from streamlit_mic_recorder import speech_to_text
from questions import (
    QUESTION_BANK,
    LANGUAGE_QUESTION_BANK,
    FOLLOW_UP_QUESTIONS,
    GOVERNMENT_CATEGORIES,
    GOVERNMENT_MCQ_BANK,
    GOVERNMENT_INTERVIEW_BANK
)
from evaluator import evaluate_answer


st.set_page_config(
    page_title="AI Interviewer",
    page_icon="🎤",
    layout="centered",
)
# Create a separate Supabase client for each candidate session
if "supabase_client" not in st.session_state:
    st.session_state.supabase_client = create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )

supabase = st.session_state.supabase_client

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
    "show_history": False,
    "questions": [],
    "results": [],
    "current": 0,
    "candidate": "",
    "education": "",
    "mode": "Text",
    "language": "",
    "logged_in": False,
    "user_id": "",
    "user_email": "",
    "history_saved": False,
    "show_profile": False,
    "profile_loaded": False,
    "show_admin": False,
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value
# Login and Registration
if not st.session_state.logged_in:

    st.title("AI Interviewer")
    st.subheader("Candidate Login")

    login_tab, signup_tab = st.tabs(["Login", "Register"])

    with login_tab:
        login_email = st.text_input("Email", key="login_email")
        login_password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        if st.button("Login"):
            try:
                response = supabase.auth.sign_in_with_password({
                    "email": login_email.strip(),
                    "password": login_password
                })

                if response.user:
                    st.session_state.logged_in = True
                    st.session_state.user_id = response.user.id
                    st.session_state.user_email = response.user.email

                    st.success("Login successful!")
                    st.rerun()

            except Exception:
                st.error("Login failed. Check your email and password.")

    with signup_tab:
        signup_name = st.text_input("Full Name", key="signup_name")
        signup_email = st.text_input("Email", key="signup_email")
        signup_password = st.text_input(
            "Create Password",
            type="password",
            key="signup_password"
        )

        if st.button("Create Account"):
            if not signup_name.strip() or not signup_email.strip():
                st.warning("Please enter your name and email.")

            elif len(signup_password) < 6:
                st.warning("Password must contain at least 6 characters.")

            else:
                try:
                    response = supabase.auth.sign_up({
                        "email": signup_email.strip(),
                        "password": signup_password
                    })

                    st.success(
                        "Account created! Check your email and verify your account. "
                        "Then return to the Login tab."
                    )

                except Exception as e:
                    st.error(f"Registration failed: {e}")
    st.stop()
# Sidebar
with st.sidebar:
    st.header("About")
    st.write("Practice complete mock interviews.")
    st.write("HR, Technical and Aptitude rounds.")
    st.write("Answer using text or voice.")
    st.divider()

    if not st.session_state.active and not st.session_state.completed:
        try:
            admin_check = (
                supabase.table("admin_users")
                .select("id")
                .eq("id", st.session_state.user_id)
                .limit(1)
                .execute()
            )

            if admin_check.data:
                if st.button("📊 Admin Dashboard"):
                    st.session_state.show_admin = True
                    st.session_state.show_history = False
                    st.session_state.show_profile = False
                    st.rerun()

        except Exception as e:
            st.error(f"Could not verify admin access: {e}")
        if st.button("📋 Interview History"):
            st.session_state.show_history = True
            st.rerun()
        if st.button("👤 My Profile"):
            st.session_state.show_profile = True
            st.session_state.show_history = False
            st.rerun()

    st.caption("AI Interviewer - Beginner Project")
    st.divider()

    if st.button("🚪 Logout"):
        supabase.auth.sign_out()

        st.session_state.logged_in = False
        st.session_state.user_id = ""
        st.session_state.user_email = ""
        st.session_state.active = False
        st.session_state.completed = False
        st.session_state.show_history = False
        st.session_state.results = []
        st.session_state.questions = []
        st.session_state.history_saved = False

        st.rerun()
# Admin Dashboard
if st.session_state.show_admin:

    st.title("📊 Admin Dashboard")
    st.write("Overview of interview performance.")

    if st.button("⬅ Back to Home"):
        st.session_state.show_admin = False
        st.rerun()

    try:
        response = (
            supabase.table("interview_history")
            .select("*")
            .order("created_at", desc=True)
            .execute()
        )

        history = response.data

        if history:

            total_interviews = len(history)

            unique_candidates = len(
                set(item["candidate_id"] for item in history)
            )

            scores = [
                float(item["overall_score"])
                for item in history
                if item["overall_score"] is not None
            ]

            average_score = (
                sum(scores) / len(scores) if scores else 0
            )

            col1, col2, col3 = st.columns(3)

            col1.metric("Total Interviews", total_interviews)
            col2.metric("Candidates with Interviews", unique_candidates)
            col3.metric("Average Score", f"{average_score:.1f}/10")

            st.subheader("Interview Statistics by Job Category")

            category_counts = {}

            for item in history:
                category = item["career_type"] or "Not specified"
                category_counts[category] = (
                    category_counts.get(category, 0) + 1
                )

            st.bar_chart(category_counts)
            
            st.subheader("Candidate-wise Performance")

            # Search candidates
            search_name = st.text_input(
                "🔍 Search Candidate by Name"
            )

            # Filter by job category
            available_categories = sorted(set(
                item["career_type"] or "Not specified"
                for item in history
            ))

            selected_category = st.selectbox(
                "Filter by Job Category",
                ["All Categories"] + available_categories
            )

            # Filter interview records
            filtered_history = history

            if search_name.strip():
                filtered_history = [
                    item for item in filtered_history
                    if search_name.lower() in
                    (item["candidate_name"] or "").lower()
                ]

            if selected_category != "All Categories":
                filtered_history = [
                    item for item in filtered_history
                    if (item["career_type"] or "Not specified")
                    == selected_category
                ]

            st.write(
                f"Showing {len(filtered_history)} interview records"
            )
            if filtered_history:
                candidate_table = []

                for item in filtered_history:
                    candidate_table.append({
                        "Candidate": item["candidate_name"],
                        "Qualification": item["qualification"],
                        "Job Category": item["career_type"],
                        "Score": f"{item['overall_score']}/10",
                        "Total Questions": item["total_questions"]
                    })

                st.dataframe(
                    candidate_table,
                    use_container_width=True,
                    hide_index=True
                )

            if filtered_history:
                for item in filtered_history:
                    with st.expander(
                        f"{item['candidate_name']} - Score: {item['overall_score']}/10"
                    ):
                        interview_date = datetime.fromisoformat(
                            item["created_at"]
                        ).astimezone(ZoneInfo("Asia/Kolkata"))

                        st.write(
                            "Date:",
                            interview_date.strftime("%d-%m-%Y, %I:%M %p")
                        )
                        st.write("Qualification:", item["qualification"])
                        st.write("Job Category:", item["career_type"])
                        st.write("Total Questions:", item["total_questions"])

                        st.download_button(
                            "📥 Download Interview Report",
                            data=item["report"] or "",
                            file_name=f"interview_report_{item['id']}.txt",
                            mime="text/plain",
                            key=f"admin_report_{item['id']}"
                        )
            else:
                st.info("No matching candidates found.")

 
        else:
            st.info("No interview records found.")

    except Exception as e:
        st.error(f"Could not load dashboard: {e}")

    st.stop()
# Candidate Profile Page
if st.session_state.show_profile:

    st.title("👤 My Profile")

    # Load saved profile from Supabase
    if not st.session_state.profile_loaded:
        try:
            response = (
                supabase.table("candidate_profiles")
                .select("*")
                .eq("id", st.session_state.user_id)
                .limit(1)
                .execute()
            )

            if response.data:
                st.session_state.profile_name = response.data[0]["full_name"] or ""
                st.session_state.profile_qualification = response.data[0]["qualification"] or ""
            else:
                st.session_state.profile_name = st.session_state.candidate
                st.session_state.profile_qualification = st.session_state.education

            st.session_state.profile_loaded = True

        except Exception as e:
            st.error(f"Could not load profile: {e}")

    st.write("Email:", st.session_state.user_email)

    profile_name = st.text_input(
        "Full Name",
        value=st.session_state.get("profile_name", "")
    )

    profile_qualification = st.text_input(
        "Qualification",
        value=st.session_state.get("profile_qualification", "")
    )

    if st.button("Save Profile"):
        try:
            profile_data = {
                "id": st.session_state.user_id,
                "full_name": profile_name.strip(),
                "qualification": profile_qualification.strip()
            }

            supabase.table("candidate_profiles").upsert(
                profile_data
            ).execute()

            st.session_state.profile_name = profile_name.strip()
            st.session_state.profile_qualification = profile_qualification.strip()

            st.success("Profile saved successfully!")

        except Exception as e:
            st.error(f"Could not save profile: {e}")

    if st.button("⬅ Back to Home"):
        st.session_state.show_profile = False
        st.rerun()

    st.stop()
# Interview History Page
if st.session_state.show_history:

    st.title("📋 Interview History")
    st.write("Your previous interview attempts.")

    if st.button("⬅ Back to Home"):
        st.session_state.show_history = False
        st.rerun()

    try:
        response = (
            supabase.table("interview_history")
            .select("*")
            .order("created_at", desc=True)
            .execute()
        )

        history = response.data

        if history:
            for item in history:
                with st.expander(
                    f"{item['candidate_name']} - Score: {item['overall_score']}/10"
                ):
                    interview_date = datetime.fromisoformat(
                        item["created_at"]
                    ).astimezone(ZoneInfo("Asia/Kolkata"))

                    st.write("Date:", interview_date.strftime("%d-%m-%Y, %I:%M %p"))
                    st.write("Qualification:", item["qualification"])
                    st.write("Job Category:", item["career_type"])
                    st.write("Government Category:", item["category"])
                    st.write("Total Questions:", item["total_questions"])

                    st.download_button(
                        "Download Report",
                        data=item["report"],
                        file_name="previous_interview_report.txt",
                        mime="text/plain",
                        key=f"history_{item['id']}"
                    )

        else:
            st.info("No previous interviews found.")

    except Exception as e:
        st.error(f"Could not load interview history: {e}")

    st.stop()
# Start page
if not st.session_state.active and not st.session_state.completed:
    st.subheader("Start Your Interview")

    name = st.text_input("Candidate Name")
    education = st.text_input("Qualification")

    career_type = st.radio(
        "Select Job Category",
        ["Private Jobs", "Government Jobs"],
        horizontal=True
    )

    if career_type == "Government Jobs":

        government_category = st.selectbox(
            "Select Government Job",
            list(GOVERNMENT_CATEGORIES.keys())
        )

        practice_mode = st.radio(
            "Select Practice Mode",
            ["Mock Interview", "Written Exam (MCQ)", "Both"],
            horizontal=True
        )
    else:
        government_category = ""
        practice_mode = "Mock Interview"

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
                st.session_state.career_type = career_type
                st.session_state.mode = mode
                st.session_state.language = ""

        interview_questions = []

        if career_type == "Private Jobs":

            # Existing private job interview questions
            hr_questions = random.sample(
                QUESTION_BANK["HR"],
                min(5, len(QUESTION_BANK["HR"])),
            )

            for question_data in hr_questions:
                interview_questions.append({
                    **question_data,
                    "round": "HR",
                    "type": "normal",
                })

            # Programming language selection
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

            # Aptitude questions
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

        elif career_type == "Government Jobs":

            # Government mock interview questions
            if practice_mode in ["Mock Interview", "Both"]:

                government_questions = GOVERNMENT_INTERVIEW_BANK.get(
                    government_category, []
                )

                for question_data in government_questions:
                    interview_questions.append({
                        **question_data,
                        "round": government_category,
                        "type": "normal",
                    })

            # Government MCQ questions
            if practice_mode in ["Written Exam (MCQ)", "Both"]:

                subjects = GOVERNMENT_MCQ_BANK.get(
                    government_category, {}
                )

                for subject, mcq_list in subjects.items():
                    for question_data in mcq_list:
                        interview_questions.append({
                            **question_data,
                            "round": subject,
                            "type": "mcq",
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


    answer = ""

    if question.get("type") == "mcq":

        answer = st.radio(
            "Choose your answer:",
            question["options"],
            key=f"mcq_{current}",
        )

    else:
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

        if transcript and transcript.strip():
            transcript_key = f"last_transcript_{current}"

            if st.session_state.get(transcript_key) != transcript:
                st.session_state[answer_key] = transcript
                st.session_state[transcript_key] = transcript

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

            # Handle MCQ questions
            if question.get("type") == "mcq":
                is_correct = answer == question["answer"]
                score = 10 if is_correct else 0

                feedback = (
                    "Correct! " + question.get("explanation", "")
                    if is_correct
                    else f"Incorrect. Correct answer: {question['answer']}. "
                    + question.get("explanation", "")
                )

                st.session_state.results.append({
                    "question": question["question"],
                    "answer": answer,
                    "score": score,
                    "feedback": feedback,
                    "matched": ["Correct answer"] if is_correct else [],
                    "missing": [] if is_correct else ["Correct answer"],
                    "sample": question["answer"],
                    "round": question["round"],
                })

                st.session_state.current += 1

                if st.session_state.current >= len(st.session_state.questions):
                    st.session_state.active = False
                    st.session_state.completed = True

                st.rerun()

            # Handle programming-language question
            elif question["type"] == "language":
                selected_language = detect_language(answer)

                if selected_language is None:
                    st.warning(
                        "Please mention Python, C, Java or C++ clearly."
                    )
                else:
                    st.session_state.language = selected_language

                    language_questions = random.sample(
                        LANGUAGE_QUESTION_BANK[selected_language],
                        min(5, len(LANGUAGE_QUESTION_BANK[selected_language])),
                    )

                    technical_questions = []

                    for question_data in language_questions:
                        technical_questions.append({
                            **question_data,
                            "round": "Technical",
                            "type": "normal",
                        })

                    st.session_state.questions[
                        current + 1:current + 1
                    ] = technical_questions

                    st.session_state.current += 1
                    st.rerun()

            # Handle normal interview questions
            else:
                evaluation = evaluate_answer(answer, question)

                st.session_state.results.append({
                    "question": question["question"],
                    "answer": answer,
                    "score": evaluation["score"],
                    "feedback": evaluation["feedback"],
                    "keyword_score": evaluation["keyword_score"],
                    "semantic_score": evaluation["semantic_score"],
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
        for result in results:
            round_name = result["round"]
            if round_name not in round_scores:
                round_scores[round_name] = []
            round_scores[round_name].append(result["score"])   
          # Calculate average score for each round
        for round_name in round_scores:
            round_scores[round_name] = round(
                sum(round_scores[round_name]) / len(round_scores[round_name]),1,)
            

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
            st.info(
                recommendations.get(
                    weakest_round,
                    f"Practise more {weakest_round} questions and revise the related concepts."
                )
            )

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
        language_display = st.session_state.language or "Not Applicable"
        report = f"""
AI INTERVIEWER REPORT

Candidate: {st.session_state.candidate}
Qualification: {st.session_state.education}
Comfortable Language: {language_display}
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
Keyword Score: {result.get('keyword_score', 'N/A')}/10
Semantic Score: {result.get('semantic_score', 'N/A')}/10
Feedback: {result['feedback']}
Matched: {', '.join(result['matched'])}
Missing: {', '.join(result['missing'])}
Suggested Answer: {result['sample']}

"""
            
        # Save interview history to Supabase
        if not st.session_state.history_saved:
            try:
                history_data = {
                    "candidate_id": st.session_state.user_id,
                    "candidate_name": st.session_state.candidate,
                    "qualification": st.session_state.education,
                    "career_type": st.session_state.get("career_type", ""),
                    "category": st.session_state.get("government_category", ""),
                    "overall_score": average,
                    "total_questions": len(results),
                    "report": report
                }

                supabase.table("interview_history").insert(
                    history_data
                ).execute()

                st.session_state.history_saved = True
                st.success("Interview history saved successfully!")

            except Exception as e:
                st.error(f"Could not save interview history: {e}")

        st.download_button(
            "📥 Download Interview Report",
            data=report,
            file_name="interview_report.txt",
            mime="text/plain",
        )

    
    if st.button("Start New Interview"):
        st.session_state.active = False
        st.session_state.completed = False
        st.session_state.history_saved = False
        st.session_state.results = []
        st.session_state.questions = []
        st.session_state.current = 0
        st.session_state.language = ""

        # Clear previous answer widget values
        for key in list(st.session_state.keys()):
            if key.startswith("answer_") or key.startswith("last_transcript_"):
                del st.session_state[key]

        st.rerun()
