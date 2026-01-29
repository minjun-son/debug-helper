from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from datetime import datetime

app = Flask(__name__)

DB_NAME = "debug.db"


# -------------------------
# Error Analyzer
# -------------------------
def analyze_error(language, error_msg):
    msg = (error_msg or "").lower()

    if language == "python":
        if "valueerror" in msg:
            return "ValueError", "input"
        if "typeerror" in msg:
            return "TypeError", "types"
        if "nameerror" in msg:
            return "NameError", "variables"
        if "indexerror" in msg:
            return "IndexError", "list"
        if "keyerror" in msg:
            return "KeyError", "dict"
        if "attributeerror" in msg:
            return "AttributeError", "oop"
        if "zerodivisionerror" in msg:
            return "ZeroDivisionError", "math"
        if "filenotfounderror" in msg:
            return "FileNotFoundError", "file"
        if "syntaxerror" in msg:
            return "SyntaxError", "syntax"
        if "indentationerror" in msg:
            return "IndentationError", "syntax"
        return "Unknown", "unknown"

    if language == "java":
        if "nullpointerexception" in msg:
            return "NullPointerException", "oop"
        if "arrayindexoutofboundsexception" in msg:
            return "ArrayIndexOutOfBoundsException", "array"
        if "numberformatexception" in msg:
            return "NumberFormatException", "input"
        if "classcastexception" in msg:
            return "ClassCastException", "types"
        if "illegalargumentexception" in msg:
            return "IllegalArgumentException", "input"
        if "arithmeticexception" in msg:
            return "ArithmeticException", "math"
        if "inputmismatchexception" in msg:
            return "InputMismatchException", "input"
        if "cannot find symbol" in msg or "';' expected" in msg:
            return "CompileError", "syntax"
        return "Unknown", "unknown"

    return "Unknown", "unknown"


# -------------------------
# Templates
# -------------------------
TEMPLATES = {
    ("python", "ValueError"): {
        "title": "Python ValueError",
        "summary": "You tried to convert or use a value in an invalid way.",
        "fix": [
            "Check what the input actually is.",
            "Use try/except to handle bad input.",
            "Validate input before converting."
        ],
        "example": (
            "try:\n"
            "    x = int(input())\n"
            "except ValueError:\n"
            "    print('Please enter a number')\n"
        )
    },

    ("java", "NullPointerException"): {
        "title": "Java NullPointerException",
        "summary": "You tried to use an object reference that is null.",
        "fix": [
            "Check which variable is null.",
            "Initialize the object.",
            "Add a null check."
        ],
        "example": (
            "if (obj == null) {\n"
            "    System.out.println(\"obj is null\");\n"
            "} else {\n"
            "    obj.doSomething();\n"
            "}\n"
        )
    }
}


# -------------------------
# Database
# -------------------------
def init_db():
    conn = sqlite3.connect(DB_NAME)

    with open("db/schema.sql", "r", encoding="utf-8") as f:
        conn.executescript(f.read())

    conn.close()


# -------------------------
# Routes
# -------------------------
@app.route("/")
def home():
    return render_template("home.html")


@app.route("/submit", methods=["POST"])
def submit():
    language = request.form["language"]
    error_msg = request.form["error"]
    code = request.form.get("code", "")
    intent = request.form.get("intent", "")

    error_type, category = analyze_error(language, error_msg)

    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO error_reports
        (language, raw_message, code_snippet, user_intent,
         error_type, category, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        language,
        error_msg,
        code,
        intent,
        error_type,
        category,
        datetime.now().isoformat()
    ))

    conn.commit()
    report_id = cur.lastrowid
    conn.close()

    return redirect(url_for("result", report_id=report_id))


@app.route("/result/<int:report_id>")
def result(report_id):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("SELECT * FROM error_reports WHERE id=?", (report_id,))
    row = cur.fetchone()

    conn.close()

    key = (row[1], row[5])
    template = TEMPLATES.get(key)

    return render_template("result.html", row=row, template=template)


@app.route("/history")
def history():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("""
        SELECT id, language, error_type, created_at
        FROM error_reports
        ORDER BY id DESC
    """)

    rows = cur.fetchall()
    conn.close()

    return render_template("history.html", rows=rows)


# -------------------------
# Run
# -------------------------
if __name__ == "__main__":
    init_db()
    app.run(debug=True)