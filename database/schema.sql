
PRAGMA foreign_keys = ON;

-- 1. Students
CREATE TABLE IF NOT EXISTS students (
    student_id TEXT PRIMARY KEY,
    display_name TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- 2. Skills
CREATE TABLE IF NOT EXISTS skills (
    skill_id TEXT PRIMARY KEY,
    skill_name TEXT NOT NULL
);

-- 3. Current mastery for each student and skill
CREATE TABLE IF NOT EXISTS student_skill_mastery (
    student_id TEXT NOT NULL,
    skill_id TEXT NOT NULL,
    mastery REAL NOT NULL CHECK (mastery >= 0 AND mastery <= 1),
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (student_id, skill_id),

    FOREIGN KEY (student_id)
        REFERENCES students(student_id),

    FOREIGN KEY (skill_id)
        REFERENCES skills(skill_id)
);

-- 4. Complete tutoring interaction history
CREATE TABLE IF NOT EXISTS interactions (
    interaction_id INTEGER PRIMARY KEY AUTOINCREMENT,

    student_id TEXT NOT NULL,
    skill_id TEXT NOT NULL,

    question TEXT NOT NULL,
    student_answer TEXT NOT NULL,
    correct INTEGER NOT NULL CHECK (correct IN (0, 1)),

    mastery_before REAL NOT NULL
        CHECK (mastery_before >= 0 AND mastery_before <= 1),

    mastery_after REAL NOT NULL
        CHECK (mastery_after >= 0 AND mastery_after <= 1),

    mastery_level TEXT NOT NULL,

    strategy TEXT NOT NULL,
    strategy_reason TEXT NOT NULL,

    llm_response TEXT,
    validation_passed INTEGER
        CHECK (validation_passed IN (0, 1) OR validation_passed IS NULL),

    fallback_used INTEGER NOT NULL DEFAULT 0
        CHECK (fallback_used IN (0, 1)),

    response_latency REAL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (student_id)
        REFERENCES students(student_id),

    FOREIGN KEY (skill_id)
        REFERENCES skills(skill_id)
);

-- 5. Indexes for commonly queried records
CREATE INDEX IF NOT EXISTS idx_interactions_student
ON interactions(student_id);

CREATE INDEX IF NOT EXISTS idx_interactions_skill
ON interactions(skill_id);

CREATE INDEX IF NOT EXISTS idx_interactions_created
ON interactions(created_at);
