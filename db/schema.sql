CREATE TABLE IF NOT EXISTS error_reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    language TEXT NOT NULL,
    raw_message TEXT NOT NULL,
    code_snippet TEXT,
    user_intent TEXT,
    error_type TEXT NOT NULL,
    category TEXT NOT NULL,
    created_at TEXT NOT NULL
);