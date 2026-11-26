
import sys
import re
from pathlib import Path

import streamlit as st

# Add the project root to Python's import path.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from services.tutoring_engine import TutoringEngine


st.set_page_config(
    page_title="LoopTutor",
    page_icon="🎓",
    layout="centered"
)


def normalize_answer(answer):
    """Normalize answers for a basic exact-match comparison."""
    return re.sub(r"[^a-z0-9]", "", str(answer).lower())


@st.cache_resource
def get_tutoring_engine():
    return TutoringEngine()


engine = get_tutoring_engine()


st.title("🎓 LoopTutor")
st.subheader("Adaptive AI-powered mathematics tutoring")

st.write(
    "LoopTutor adapts its tutoring strategy using estimated "
    "student mastery and the correctness of the latest answer."
)

st.divider()

# Demo configuration.
st.sidebar.header("Tutor configuration")
st.sidebar.caption(
    "Demonstration settings. The expected answer is used "
    "internally to evaluate the student's response."
)

student_id = st.sidebar.text_input(
    "Student ID",
    value="demo_student"
)

skill_id = st.sidebar.text_input(
    "Skill ID",
    value="linear_equations"
)

skill_name = st.sidebar.text_input(
    "Skill name",
    value="Linear Equations"
)

question = st.sidebar.text_area(
    "Tutoring question",
    value="Solve for x: 2x + 3 = 11."
)

expected_answer = st.sidebar.text_input(
    "Expected answer",
    value="x=4"
)

st.markdown("### Your practice question")
st.write(question)

with st.form("answer_form"):
    student_answer = st.text_input(
        "Enter your answer"
    )

    submitted = st.form_submit_button(
        "Submit answer",
        type="primary"
    )

if submitted:
    if not all([
        student_id.strip(),
        skill_id.strip(),
        skill_name.strip(),
        question.strip(),
        expected_answer.strip(),
        student_answer.strip()
    ]):
        st.error("Please complete all fields before submitting.")

    else:
        correct = (
            normalize_answer(student_answer)
            == normalize_answer(expected_answer)
        )

        try:
            with st.spinner("LoopTutor is preparing your feedback..."):
                result = engine.process_answer(
                    student_id=student_id.strip(),
                    skill_id=skill_id.strip(),
                    question=question.strip(),
                    student_answer=student_answer.strip(),
                    correct=correct,
                    expected_answer=expected_answer.strip(),
                    skill_name=skill_name.strip()
                )

            st.session_state["last_result"] = result
            st.session_state["last_correct"] = correct

        except Exception as error:
            st.error(f"An error occurred: {error}")


# Display the latest tutoring result.
if "last_result" in st.session_state:
    result = st.session_state["last_result"]
    correct = st.session_state["last_correct"]

    st.divider()
    st.markdown("### Your tutoring feedback")

    if correct:
        st.success("Your answer is correct!")
    else:
        st.warning("Your answer is not correct yet. Let's work on it.")

    st.markdown("**LoopTutor says:**")
    st.write(result.get("response", "No response was returned."))

    st.markdown("### Adaptation trace")

    decision = result.get("supervisor_decision", {})

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Mastery before",
            f"{result.get('mastery_before', 0):.3f}"
            if result.get("mastery_before") is not None
            else "N/A"
        )

    with col2:
        st.metric(
            "Mastery after",
            f"{result.get('mastery_after', 0):.3f}"
            if result.get("mastery_after") is not None
            else "N/A"
        )

    st.write(
        "**Selected teaching strategy:**",
        result.get("strategy", decision.get("strategy", "N/A"))
    )

    st.write(
        "**Reason:**",
        decision.get("reason", "See the saved adaptation trace.")
    )

    st.write(
        "**Fallback used:**",
        bool(result.get("fallback_used", False))
    )

    st.write(
        "**Interaction ID:**",
        result.get("interaction_id", "N/A")
    )

    if result.get("error"):
        st.caption(f"Generation note: {result['error']}")
