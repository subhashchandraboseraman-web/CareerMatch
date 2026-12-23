
import os
import re
import uuid

from werkzeug.utils import secure_filename
from pypdf import PdfReader


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads", "resumes")
MAX_RESUME_SIZE = 5 * 1024 * 1024

SKILL_ALIASES = {
    "ml": "machine learning",
    "dl": "deep learning",
    "nlp": "natural language processing",
    "js": "javascript",
    "react.js": "react",
    "nodejs": "node.js",
    "sklearn": "scikit-learn",
    "postgres": "postgresql",
    "mongo db": "mongodb",
    "gcp": "google cloud",
    "k8s": "kubernetes",
    "spring boot": "spring",
    "dbms": "database",
}

SKILL_KEYWORDS = {
    "python": ["python"],
    "java": ["java"],
    "javascript": ["javascript", "js"],
    "html": ["html"],
    "css": ["css"],
    "react": ["react", "react.js"],
    "flask": ["flask"],
    "django": ["django"],
    "sql": ["sql"],
    "mysql": ["mysql"],
    "postgresql": ["postgresql", "postgres"],
    "mongodb": ["mongodb", "mongo db"],
    "machine learning": ["machine learning", "ml"],
    "tensorflow": ["tensorflow"],
    "pandas": ["pandas"],
    "numpy": ["numpy"],
    "scikit-learn": ["scikit-learn", "sklearn"],
    "excel": ["excel", "ms excel"],
    "power bi": ["power bi"],
    "tableau": ["tableau"],
    "aws": ["aws", "amazon web services"],
    "docker": ["docker"],
    "git": ["git", "github"],
    "linux": ["linux"],
    "c": ["c programming"],
    "c++": ["c++"],
    "c#": ["c#"],
    "php": ["php"],
    "node.js": ["node.js", "nodejs"],
    "rest api": ["rest api", "restful api"],
    "networking": ["networking"],
    "cybersecurity": ["cybersecurity", "cyber security"],
    "communication": ["communication"],
    "leadership": ["leadership"],
    "problem solving": ["problem solving", "problem-solving"],
    "data analysis": ["data analysis", "data analytics"],
    "data science": ["data science"],
    "deep learning": ["deep learning", "dl"],
    "natural language processing": ["natural language processing", "nlp"],
    "computer vision": ["computer vision"],
    "pytorch": ["pytorch", "torch"],
    "opencv": ["opencv", "open cv"],
    "matplotlib": ["matplotlib"],
    "seaborn": ["seaborn"],
    "scipy": ["scipy"],
    "statistics": ["statistics", "statistical analysis"],
    "azure": ["azure", "microsoft azure"],
    "google cloud": ["google cloud", "gcp"],
    "kubernetes": ["kubernetes", "k8s"],
    "jenkins": ["jenkins"],
    "ci/cd": ["ci/cd", "continuous integration"],
    "agile": ["agile"],
    "scrum": ["scrum"],
    "communication skills": ["communication skills"],
    "spring": ["spring", "spring boot"],
    "database": ["database", "dbms"],
    "figma": ["figma"],
    "ui design": ["ui design", "user interface design"],
    "ux design": ["ux design", "user experience design"],
    "prototyping": ["prototyping", "prototype"],
}

def normalize_skill(skill):
    skill = str(skill).strip().lower()
    return SKILL_ALIASES.get(skill, skill)

def allowed_file(filename):
    return (
        bool(filename)
        and "." in filename
        and filename.rsplit(".", 1)[1].lower() == "pdf"
    )


def extract_resume_text(file_path):
    reader = PdfReader(file_path)

    if reader.is_encrypted:
        raise ValueError("Password-protected PDFs are not supported.")

    pages = []

    for page in reader.pages:
        pages.append(page.extract_text() or "")

    return "\n".join(pages).strip()


def detect_skills(text):
    if not text:
        return []

    text = text.lower()
    detected = set()

    for skill, keywords in SKILL_KEYWORDS.items():
        for keyword in keywords:
            pattern = (
                r"(?<![a-z0-9])"
                + re.escape(keyword)
                + r"(?![a-z0-9])"
            )

            if re.search(pattern, text):
                detected.add(normalize_skill(skill))
                break

    return sorted(detected)


def save_resume(uploaded_file, user_id):
    if not uploaded_file or not uploaded_file.filename:
        raise ValueError("Please select a resume.")

    if not allowed_file(uploaded_file.filename):
        raise ValueError("Only PDF resumes are allowed.")

    uploaded_file.stream.seek(0, os.SEEK_END)
    file_size = uploaded_file.stream.tell()
    uploaded_file.stream.seek(0)

    if file_size == 0:
        raise ValueError("The selected PDF is empty.")

    if file_size > MAX_RESUME_SIZE:
        raise ValueError("Resume size must not exceed 5 MB.")

        # Verify that the uploaded file contains a PDF header.
    uploaded_file.stream.seek(0)
    pdf_header = uploaded_file.stream.read(1024)
    uploaded_file.stream.seek(0)

    if b"%PDF-" not in pdf_header:
        raise ValueError("Invalid PDF file. Please upload a genuine PDF.")

    os.makedirs(UPLOAD_FOLDER, exist_ok=True)

    original_name = secure_filename(uploaded_file.filename)

    if not original_name:
        raise ValueError("Invalid filename.")

    filename = f"{user_id}_{uuid.uuid4().hex}.pdf"
    file_path = os.path.join(UPLOAD_FOLDER, filename)

    uploaded_file.save(file_path)

    try:
        resume_text = extract_resume_text(file_path)

        if not resume_text:
            raise ValueError("No readable text found in the PDF.")

        skills = detect_skills(resume_text)

        return {
            "filename": filename,
            "skills": skills,
            "text": resume_text,
        }

    except Exception:
        if os.path.exists(file_path):
            os.remove(file_path)
        raise


def calculate_skill_match(resume_skills, job_skills):
    import json

    if isinstance(job_skills, str):
        try:
            job_skills = json.loads(job_skills)
        except (ValueError, TypeError):
            job_skills = [
                skill.strip()
                for skill in job_skills.split(",")
                if skill.strip()
            ]

    resume_set = {
        normalize_skill(skill)
        for skill in resume_skills
    }

    job_set = {
        normalize_skill(skill)
        for skill in job_skills
    }

    if not job_set:
        return {
            "matched_skills": [],
            "missing_skills": [],
            "match_percentage": 0,
        }

    matched = sorted(resume_set.intersection(job_set))
    missing = sorted(job_set - resume_set)

    percentage = round(
        (len(matched) / len(job_set)) * 100
    )

    return {
        "matched_skills": matched,
        "missing_skills": missing,
        "match_percentage": percentage,
    }