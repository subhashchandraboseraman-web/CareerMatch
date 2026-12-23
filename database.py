
import sqlite3
import json

DATABASE = "jobs.db"

SAMPLE_JOBS = [
    {
        "title": "Python Developer",
        "company": "TechNova Solutions",
        "category": "Software Development",
        "location": "Bangalore",
        "salary": "3-6 LPA",
        "skills": ["python", "flask", "sql", "git"],
        "description": "Develop backend applications and REST APIs."
    },
    {
        "title": "Frontend Developer",
        "company": "WebWorks",
        "category": "Web Development",
        "location": "Chennai",
        "salary": "3-5 LPA",
        "skills": ["html", "css", "javascript", "react"],
        "description": "Build responsive and interactive websites."
    },
    {
        "title": "Data Analyst",
        "company": "DataVision",
        "category": "Data Science",
        "location": "Bangalore",
        "salary": "4-7 LPA",
        "skills": ["python", "sql", "excel", "power bi"],
        "description": "Analyze datasets and prepare business reports."
    },
    {
        "title": "Machine Learning Engineer",
        "company": "AI Innovations",
        "category": "Artificial Intelligence",
        "location": "Hyderabad",
        "salary": "5-9 LPA",
        "skills": ["python", "machine learning", "pandas", "scikit-learn"],
        "description": "Develop and evaluate machine learning models."
    },
    {
        "title": "Java Developer",
        "company": "CodeCraft",
        "category": "Software Development",
        "location": "Chennai",
        "salary": "3-6 LPA",
        "skills": ["java", "spring", "sql", "git"],
        "description": "Develop Java applications and backend services."
    },
    {
        "title": "Data Scientist",
        "company": "Analytics Hub",
        "category": "Data Science",
        "location": "Pune",
        "salary": "5-8 LPA",
        "skills": ["python", "statistics", "machine learning", "pandas"],
        "description": "Build predictive models and extract insights."
    },
    {
        "title": "Full Stack Developer",
        "company": "DigitalEdge",
        "category": "Web Development",
        "location": "Bangalore",
        "salary": "4-8 LPA",
        "skills": ["html", "css", "javascript", "python", "sql"],
        "description": "Develop complete frontend and backend applications."
    },
    {
        "title": "AI Engineer",
        "company": "FutureTech AI",
        "category": "Artificial Intelligence",
        "location": "Hyderabad",
        "salary": "5-10 LPA",
        "skills": ["python", "deep learning", "tensorflow", "pandas"],
        "description": "Develop AI-powered software solutions."
    },
    {
        "title": "SQL Database Developer",
        "company": "DatabasePro",
        "category": "Database",
        "location": "Coimbatore",
        "salary": "3-5 LPA",
        "skills": ["sql", "mysql", "database", "python"],
        "description": "Design and maintain relational databases."
    },
    {
        "title": "UI/UX Designer",
        "company": "Creative Pixel",
        "category": "Design",
        "location": "Chennai",
        "salary": "3-5 LPA",
        "skills": ["figma", "ui design", "ux design", "prototyping"],
        "description": "Create user-friendly interfaces and prototypes."
    },
    {
        "title": "Cybersecurity Analyst",
        "company": "SecureNet",
        "category": "Cybersecurity",
        "location": "Pune",
        "salary": "4-7 LPA",
        "skills": ["networking", "linux", "cybersecurity", "python"],
        "description": "Monitor systems and identify security risks."
    },
    {
        "title": "Cloud Engineer",
        "company": "CloudFirst",
        "category": "Cloud Computing",
        "location": "Bangalore",
        "salary": "4-8 LPA",
        "skills": ["aws", "linux", "docker", "python"],
        "description": "Manage cloud infrastructure and deployments."
    }
]


def get_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database():
    conn = get_connection()
    cursor = conn.cursor()

    # Existing jobs table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            company TEXT NOT NULL,
            category TEXT NOT NULL,
            location TEXT NOT NULL,
            salary TEXT NOT NULL,
            skills TEXT NOT NULL,
            description TEXT NOT NULL
        )
    """)

    # Existing search history table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS search_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT NOT NULL,
            student_skills TEXT NOT NULL,
            category TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # New users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL
                CHECK (role IN ('student', 'recruiter', 'admin')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # New student profiles table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS student_profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL UNIQUE,
            skills TEXT DEFAULT '',
            education TEXT DEFAULT '',
            location TEXT DEFAULT '',
            experience TEXT DEFAULT '',
            FOREIGN KEY (user_id)
                REFERENCES users(id)
                ON DELETE CASCADE
        )
    """)

    # Add resume filename support to existing student profiles.
    profile_columns = [
        row["name"]
        for row in conn.execute(
            "PRAGMA table_info(student_profiles)"
        ).fetchall()
    ]

    if "resume_filename" not in profile_columns:
        conn.execute("""
            ALTER TABLE student_profiles
            ADD COLUMN resume_filename TEXT DEFAULT ''
        """)

    # Job applications table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,

            student_id INTEGER NOT NULL,
            job_id INTEGER NOT NULL,

            status TEXT NOT NULL DEFAULT 'Pending'
                CHECK (
                    status IN (
                        'Pending',
                        'Shortlisted',
                        'Rejected',
                        'Hired'
                    )
                ),

            applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (student_id)
                REFERENCES users(id)
                ON DELETE CASCADE,

            FOREIGN KEY (job_id)
                REFERENCES jobs(id)
                ON DELETE CASCADE,

            UNIQUE (student_id, job_id)
        )
    """)

    # Safely migrate existing jobs table for recruiter functionality
    job_columns = {
        column["name"]
        for column in cursor.execute(
            "PRAGMA table_info(jobs)"
        ).fetchall()
    }

    if "recruiter_id" not in job_columns:
        cursor.execute("""
            ALTER TABLE jobs
            ADD COLUMN recruiter_id INTEGER
            REFERENCES users(id) ON DELETE SET NULL
        """)

    if "status" not in job_columns:
        cursor.execute("""
            ALTER TABLE jobs
            ADD COLUMN status TEXT NOT NULL DEFAULT 'active'
        """)

    # Student learning progress table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS learning_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,

            student_id INTEGER NOT NULL,
            skill TEXT NOT NULL,
            topic TEXT NOT NULL,

            completed INTEGER NOT NULL DEFAULT 0
                CHECK (completed IN (0, 1)),

            completed_at TIMESTAMP,

            FOREIGN KEY (student_id)
                REFERENCES users(id)
                ON DELETE CASCADE,

            UNIQUE (student_id, skill, topic)
        )
    """)

    # Insert sample jobs only when the jobs table is empty
    count = cursor.execute(
        "SELECT COUNT(*) FROM jobs"
    ).fetchone()[0]

    if count == 0:
        for job in SAMPLE_JOBS:
            cursor.execute("""
                INSERT INTO jobs
                (title, company, category, location,
                 salary, skills, description)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                job["title"],
                job["company"],
                job["category"],
                job["location"],
                job["salary"],
                json.dumps(job["skills"]),
                job["description"]
            ))

    conn.commit()
    conn.close()


def get_all_jobs():
    conn = get_connection()

    rows = conn.execute("""
        SELECT *
        FROM jobs
        WHERE status = 'active'
        ORDER BY title
    """).fetchall()

    conn.close()

    jobs = []

    for row in rows:
        job = dict(row)
        job["skills"] = json.loads(job["skills"])
        jobs.append(job)

    return jobs