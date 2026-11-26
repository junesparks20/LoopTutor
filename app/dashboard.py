
import sqlite3
from pathlib import Path
from collections import defaultdict

import streamlit as st
import plotly.graph_objects as go


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="LoopTutor Analytics",
    page_icon="📊",
    layout="wide"
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE_PATH = PROJECT_ROOT / "database" / "looptutor.db"


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

def load_interactions():

    if not DATABASE_PATH.exists():
        st.error(f"Database not found: {DATABASE_PATH}")
        return []

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                interaction_id,
                student_id,
                skill_id,
                question,
                student_answer,
                correct,
                mastery_before,
                mastery_after,
                mastery_level,
                strategy,
                strategy_reason,
                llm_response,
                validation_passed,
                fallback_used,
                response_latency,
                created_at
            FROM interactions
            ORDER BY created_at ASC, interaction_id ASC
        """)

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

st.title("📊 LoopTutor Analytics Dashboard")

st.write(
    "Monitor student mastery, tutoring strategies, "
    "response validation and interaction history."
)

all_data = load_interactions()

if not all_data:
    st.info(
        "No tutoring interactions are available yet. "
        "Submit answers through the tutoring interface first."
    )
    st.stop()


# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.header("Dashboard filters")

students = sorted({
    row["student_id"]
    for row in all_data
    if row["student_id"] is not None
})

selected_student = st.sidebar.selectbox(
    "Select student",
    ["All students"] + students
)

filtered_data = all_data

if selected_student != "All students":
    filtered_data = [
        row for row in filtered_data
        if row["student_id"] == selected_student
    ]


skills = sorted({
    row["skill_id"]
    for row in filtered_data
    if row["skill_id"] is not None
})

selected_skill = st.sidebar.selectbox(
    "Select skill",
    ["All skills"] + skills
)

if selected_skill != "All skills":
    filtered_data = [
        row for row in filtered_data
        if row["skill_id"] == selected_skill
    ]

if not filtered_data:
    st.warning("No interactions match the selected filters.")
    st.stop()


# --------------------------------------------------
# KEY PERFORMANCE INDICATORS
# --------------------------------------------------

total = len(filtered_data)

correct = sum(
    row["correct"] == 1 for row in filtered_data
)

incorrect = sum(
    row["correct"] == 0 for row in filtered_data
)

accuracy = correct / total * 100 if total else 0

fallback_count = sum(
    row["fallback_used"] == 1 for row in filtered_data
)

fallback_rate = fallback_count / total * 100 if total else 0

latencies = [
    float(row["response_latency"])
    for row in filtered_data
    if row["response_latency"] is not None
]

average_latency = (
    sum(latencies) / len(latencies)
    if latencies else None
)


st.subheader("Overview")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Interactions", total)
col2.metric("Correct answers", correct)
col3.metric("Accuracy", f"{accuracy:.1f}%")
col4.metric("Fallback rate", f"{fallback_rate:.1f}%")

col5.metric(
    "Average latency",
    f"{average_latency:.2f}s"
    if average_latency is not None else "N/A"
)

st.divider()


# --------------------------------------------------
# 1. MASTERY PROGRESSION
# --------------------------------------------------

st.subheader("1. Student Mastery Progression")

attempt_counts = defaultdict(int)
mastery_series = defaultdict(list)

for row in filtered_data:

    key = (row["student_id"], row["skill_id"])

    attempt_counts[key] += 1

    if row["mastery_after"] is not None:

        mastery_series[key].append({
            "attempt": attempt_counts[key],
            "mastery": float(row["mastery_after"])
        })


fig_mastery = go.Figure()

for key, values in mastery_series.items():

    student, skill = key

    fig_mastery.add_trace(
        go.Scatter(
            x=[item["attempt"] for item in values],
            y=[item["mastery"] for item in values],
            mode="lines+markers",
            name=f"{student} - {skill}"
        )
    )

fig_mastery.update_layout(
    title="Mastery progression across interactions",
    xaxis_title="Interaction number",
    yaxis_title="Estimated mastery",
    yaxis=dict(range=[0, 1])
)

st.plotly_chart(fig_mastery, use_container_width=True)


st.divider()


# --------------------------------------------------
# 2. CORRECTNESS ANALYSIS
# --------------------------------------------------

st.subheader("2. Student Answer Performance")

fig_correctness = go.Figure(
    data=[
        go.Bar(
            x=["Correct", "Incorrect"],
            y=[correct, incorrect],
            text=[correct, incorrect],
            textposition="auto"
        )
    ]
)

fig_correctness.update_layout(
    title="Correct vs Incorrect Answers",
    xaxis_title="Answer result",
    yaxis_title="Number of interactions"
)

st.plotly_chart(
    fig_correctness,
    use_container_width=True
)


st.divider()


# --------------------------------------------------
# 3. TEACHING STRATEGY DISTRIBUTION
# --------------------------------------------------

st.subheader("3. Teaching Strategy Distribution")

strategy_counts = defaultdict(int)

for row in filtered_data:
    strategy_counts[row["strategy"] or "Unknown"] += 1

fig_strategy = go.Figure(
    data=[
        go.Pie(
            labels=list(strategy_counts.keys()),
            values=list(strategy_counts.values()),
            hole=0.4
        )
    ]
)

fig_strategy.update_layout(
    title="Distribution of Selected Teaching Strategies"
)

st.plotly_chart(
    fig_strategy,
    use_container_width=True
)


st.divider()


# --------------------------------------------------
# 4. FALLBACK ANALYSIS
# --------------------------------------------------

st.subheader("4. Response Generation and Fallback Analysis")

accepted_count = sum(
    row["validation_passed"] == 1
    and row["fallback_used"] == 0
    for row in filtered_data
)

fig_fallback = go.Figure(
    data=[
        go.Bar(
            x=["Accepted without fallback", "Fallback used"],
            y=[accepted_count, fallback_count],
            text=[accepted_count, fallback_count],
            textposition="auto"
        )
    ]
)

fig_fallback.update_layout(
    title="Response Validation and Fallback",
    yaxis_title="Number of interactions"
)

st.plotly_chart(
    fig_fallback,
    use_container_width=True
)


# --------------------------------------------------
# 5. RESPONSE LATENCY
# --------------------------------------------------

st.subheader("5. Response Latency")

if latencies:

    fig_latency = go.Figure(
        data=[
            go.Histogram(
                x=latencies,
                nbinsx=10
            )
        ]
    )

    fig_latency.update_layout(
        title="Distribution of Response Latency",
        xaxis_title="Latency (seconds)",
        yaxis_title="Number of interactions"
    )

    st.plotly_chart(
        fig_latency,
        use_container_width=True
    )

else:
    st.info("No response latency data available.")


st.divider()


# --------------------------------------------------
# 6. INTERACTION HISTORY
# --------------------------------------------------


# --------------------------------------------------
# 6. INTERACTION HISTORY
# --------------------------------------------------

st.subheader("6. Interaction History")

display_columns = [
    "interaction_id",
    "student_id",
    "skill_id",
    "correct",
    "mastery_before",
    "mastery_after",
    "strategy",
    "validation_passed",
    "fallback_used",
    "response_latency",
    "created_at"
]

# Display newest interactions first
display_data = list(reversed(filtered_data))

st.caption(
    f"Showing {len(display_data)} saved interactions"
)

for row in display_data:

    with st.expander(
        f"Interaction {row['interaction_id']} "
        f"| {row['strategy'] or 'Unknown strategy'}"
    ):

        col1, col2 = st.columns(2)

        with col1:
            st.write("**Student ID:**", row["student_id"])
            st.write("**Skill:**", row["skill_id"])
            st.write("**Correct:**",
                     "Yes" if row["correct"] == 1 else "No")
            st.write("**Strategy:**", row["strategy"])

        with col2:
            st.write("**Mastery before:**", row["mastery_before"])
            st.write("**Mastery after:**", row["mastery_after"])
            st.write("**Validation passed:**", row["validation_passed"])
            st.write("**Fallback used:**", row["fallback_used"])

        st.write("**Response latency:**", row["response_latency"])
        st.write("**Date:**", row["created_at"])

        st.write("**Question:**")
        st.write(row["question"])

        st.write("**Student answer:**")
        st.write(row["student_answer"])

        st.write("**Tutor response:**")
        st.write(row["llm_response"])

        st.write("**Adaptation reason:**")
        st.write(row["strategy_reason"])


st.caption(
    "All dashboard information is retrieved directly "
    "from the LoopTutor SQLite database."
)
