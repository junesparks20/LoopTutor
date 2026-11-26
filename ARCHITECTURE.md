# LoopTutor — Application Architecture

## 1. Project Overview

LoopTutor is an adaptive LLM-based tutoring application that integrates Bayesian Knowledge Tracing (BKT), a rule-based pedagogical supervisor and an LLM response generator.

The application aims to close the adaptation loop by using estimated student knowledge to determine an appropriate teaching strategy and generate strategy-constrained tutoring responses.

## 2. Development Environment

| Technology | Responsibility |
|---|---|
| Python 3.12 | Application logic |
| VS Code | Application development |
| SQLite | Data persistence |
| Streamlit | Student-facing interface |
| Plotly | Progress visualisation |
| Gemini API | Tutoring response generation |

Google Colab and Google Drive will remain the research and experimentation environment.

## 3. Application Components

### 3.1 BKT Student Model
- Maintains estimated mastery for each student-skill pair.
- Updates mastery based on student responses.
- Provides mastery estimates to the pedagogical supervisor.

Existing implementation: `bkt_model.py`

### 3.2 Pedagogical Supervisor
- Receives the updated mastery estimate and correctness of the latest answer.
- Determines the mastery category.
- Selects a pedagogical strategy.
- Provides a reason for the strategy decision.

Existing implementation: `pedagogical_supervisor.py`

### 3.3 Gemini Response Service
- Receives the question, student response and supervisor-selected strategy.
- Generates a tutoring response consistent with the selected strategy.
- Does not independently select or override the pedagogical strategy.

Planned module: `services/gemini_service.py`

### 3.4 Response Validator
- Checks whether the response is non-empty.
- Checks strategy adherence.
- Checks for answer leakage.
- Rejects responses that fail validation.

Planned module: `services/response_validator.py`

### 3.5 Fallback Response System
- Provides predefined responses for each supported strategy.
- Is used when Gemini generation fails or the response is rejected.

Planned module: `services/fallback_templates.py`

### 3.6 Tutoring Engine
- Coordinates the BKT model, pedagogical supervisor, Gemini service, validator and fallback system.
- Maintains the order of the tutoring workflow.
- Produces an adaptation trace for each interaction.

Planned module: `services/tutoring_engine.py`

### 3.7 SQLite Database
Stores:
- Student records.
- Skills.
- Student-skill mastery estimates.
- Student interactions.
- Selected pedagogical strategies.
- Generated tutoring responses.
- Validation and fallback information.

Planned modules: `database/db.py`, `database/schema.sql` and `database/repository.py`.

### 3.8 Streamlit Interface
- Accepts student questions and answers.
- Displays tutoring feedback.
- Shows the current interaction and relevant mastery information.

Planned module: `app/streamlit_app.py`

### 3.9 Plotly Dashboard
- Displays mastery estimates.
- Visualises interaction history.
- Shows strategy selection and usage.

Planned module: `app/dashboard.py`

## 4. Tutoring Interaction Workflow

1. The student submits an answer through Streamlit.
2. The tutoring engine identifies the student and skill.
3. BKT updates the student's mastery estimate using the response.
4. The pedagogical supervisor receives the updated mastery and answer correctness.
5. The supervisor selects a teaching strategy and provides a decision reason.
6. Gemini generates a response constrained by that strategy.
7. The response validator evaluates the generated response.
8. If generation fails or validation rejects the response, the fallback system supplies a predefined response.
9. The interaction, mastery information, strategy and response details are stored in SQLite.
10. Streamlit displays the tutoring response.

## 5. Adaptation Trace

Each interaction should retain enough information to explain the tutoring decision:

- Student identifier.
- Skill identifier.
- Question and student answer.
- Correctness.
- Mastery before and after the update.
- Selected mastery category.
- Selected pedagogical strategy.
- Supervisor decision reason.
- Generated response.
- Validation result.
- Whether fallback was used.
- Response generation latency.

## 6. Initial Application Scope

The first working version will use:
- A single demonstration student.
- Multiple skills.
- Dynamic mastery tracking.
- Rule-based pedagogical adaptation.
- Gemini-generated tutoring feedback.
- Response validation and fallback.
- Persistent interaction history.

The database design will support multiple students in future versions.

## 7. Research and Implementation Boundaries

- Existing research notebooks and experimental results will remain in Google Drive.
- Existing BKT and supervisor implementations will be reused.
- Gemini integration will be extracted from the existing Stage 5 experiments.
- The LLM will generate language, while the pedagogical supervisor controls strategy selection.
- The application will retain an adaptation trace for explainability.
- Application functionality will be evaluated separately from claims about improved student learning.

## 8. Implementation Roadmap

| Stage | Task |
|---|---|
| 7.1 | Project setup and existing-code inspection |
| 7.2 | Application architecture |
| 7.3 | SQLite database |
| 7.4 | Tutoring engine integration |
| 7.5 | Streamlit interface |
| 7.6 | Plotly dashboard |
| 7.7 | End-to-end testing |