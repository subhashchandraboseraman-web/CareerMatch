import os
import re
import json
import webbrowser
import threading

from job_service import get_recruiter_jobs, get_recruiter_dashboard_stats

from resume_analysis_service import analyze_student_resume

from dotenv import load_dotenv
from flask import (
    Flask, render_template, request,
    redirect, url_for, flash
)
from flask_login import (
    LoginManager, UserMixin,
    login_user, logout_user,
    login_required, current_user
)
from flask_wtf.csrf import CSRFProtect
from resume_service import save_resume, UPLOAD_FOLDER
from werkzeug.security import check_password_hash

from database import initialize_database, get_connection, get_all_jobs
from auth_service import (
    register_user,
    authenticate_user,
    get_user_by_id
)
from application_service import (
    apply_for_job,
    get_student_applications
)
from recruiter_application_service import (
    get_recruiter_applicants,
    update_application_status
)
from job_service import (
    create_job,
    get_recruiter_jobs,
    update_job,
    delete_job,
    update_job_status
)
from skill_gap_service import analyze_skill_gaps
from roadmap_service import generate_learning_roadmap
from learning_progress_service import (
    get_learning_progress,
    update_learning_progress
)


load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv(
    "SECRET_KEY",
    "temporary-local-development-secret-change-before-deployment"
)

app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

# Enable CSRF protection for POST requests.
csrf = CSRFProtect(app)

# Flask-Login configuration.
login_manager = LoginManager()
login_manager.login_view = "login"
login_manager.login_message = "Please log in to access this page."
login_manager.init_app(app)


class User(UserMixin):
    def __init__(self, user_data):
        self.id = str(user_data["id"])
        self.name = user_data["name"]
        self.email = user_data["email"]
        self.role = user_data["role"]


@login_manager.user_loader
def load_user(user_id):
    user_data = get_user_by_id(user_id)

    if user_data:
        return User(user_data)

    return None


initialize_database()


def normalize_skill(skill):
    skill = skill.lower().strip()
    skill = re.sub(r"\s+", " ", skill)


    aliases = {
        "js": "javascript",
        "py": "python",
        "ml": "machine learning",
        "powerbi": "power bi",
        "reactjs": "react",
        "scikit learn": "scikit-learn",

        # AWS synonyms
        "amazon web services": "aws",
        "aws cloud": "aws",

        # Python synonyms
        "python programming": "python",
        "python programming language": "python",

        # Machine learning synonyms
        "machine-learning": "machine learning",
        "ml engineering": "machine learning",

        # SQL synonyms
        "structured query language": "sql",

        # Deep learning synonyms
        "deep-learning": "deep learning"
    }


    return aliases.get(skill, skill)


def parse_skills(text):
    return {
        normalize_skill(skill)
        for skill in text.split(",")
        if skill.strip()
    }

SKILL_WEIGHTS = {
    # Core programming skills
    "python": 3,
    "java": 3,
    "javascript": 3,
    "sql": 3,

    # Frameworks and technical tools
    "flask": 2,
    "react": 2,
    "spring": 2,
    "tensorflow": 2,
    "pandas": 2,
    "scikit-learn": 2,
    "docker": 2,
    "aws": 2,
    "linux": 2,
    "mysql": 2,

    # Other technical skills
    "html": 1,
    "css": 1,
    "git": 1,
    "excel": 1,
    "power bi": 1,
    "statistics": 1,
    "machine learning": 1,
    "deep learning": 1,
    "networking": 1,
    "cybersecurity": 1,
    "database": 1,
    "figma": 1,
    "ui design": 1,
    "ux design": 1,
    "prototyping": 1
}


def recommend_jobs(student_skills, category="All"):
    jobs = get_all_jobs()
    recommendations = []

    for job in jobs:
        if category != "All" and job["category"] != category:
            continue

        required_skills = {
            normalize_skill(skill) for skill in job["skills"]
        }

        matched = student_skills.intersection(required_skills)
        missing = required_skills - student_skills

        total_weight = sum(
            SKILL_WEIGHTS.get(skill, 1)
            for skill in required_skills
        )

        matched_weight = sum(
            SKILL_WEIGHTS.get(skill, 1)
            for skill in matched
        )

        score = round(
            (matched_weight / total_weight) * 100
        ) if total_weight else 0

        job["match_score"] = score
        job["matched_skills"] = sorted(matched)
        job["missing_skills"] = sorted(missing)
        job["matched_weight"] = matched_weight
        job["total_weight"] = total_weight

        recommendations.append(job)

    recommendations.sort(
        key=lambda job: (
            job["match_score"],
            len(job["matched_skills"])
        ),
        reverse=True
    )

    return recommendations[:8]



CATEGORIES = [
    "All",
    "Software Development",
    "Web Development",
    "Data Science",
    "Artificial Intelligence",
    "Database",
    "Design",
    "Cybersecurity",
    "Cloud Computing"
]


@app.route("/")
def home():
    return render_template("index.html", categories=CATEGORIES)


@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        name = request.form.get("name", "")
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        role = request.form.get("role", "student")

        success, message = register_user(
            name, email, password, role
        )

        if success:
            flash("Registration successful. Please log in.", "success")
            return redirect(url_for("login"))

        flash(message, "error")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "")
        password = request.form.get("password", "")

        user_data = authenticate_user(email, password)

        if user_data:
            user = User(user_data)
            login_user(user)

            flash("Welcome back!", "success")
            return redirect(url_for("dashboard"))

        flash("Invalid email or password.", "error")

    return render_template("login.html")


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "success")
    return redirect(url_for("home"))


@app.route("/recruiter/dashboard")
@login_required
def recruiter_dashboard():
    if current_user.role != "recruiter":
        return "Recruiter access only", 403

    recruiter_id = int(current_user.id)

    jobs = get_recruiter_jobs(recruiter_id)
    stats = get_recruiter_dashboard_stats(recruiter_id)

    return render_template(
        "recruiter_dashboard.html",
        jobs=jobs,
        stats=stats
    )


@app.route("/recruiter/post-job", methods=["GET", "POST"])
@login_required
def post_job():
    if current_user.role != "recruiter":
        return "Recruiter access only", 403

    if request.method == "POST":
        success, result = create_job(
            recruiter_id=int(current_user.id),
            title=request.form.get("title", ""),
            company=request.form.get("company", ""),
            category=request.form.get("category", ""),
            location=request.form.get("location", ""),
            salary=request.form.get("salary", ""),
            skills=request.form.get("skills", ""),
            description=request.form.get("description", "")
        )

        if success:
            flash("Job posted successfully!", "success")
            return redirect(url_for("recruiter_dashboard"))

        flash(str(result), "error")

    return render_template("post_job.html")

@app.route("/recruiter/edit-job/<int:job_id>", methods=["GET", "POST"])
@login_required
def edit_job(job_id):

    if current_user.role != "recruiter":
        flash("Access denied.", "error")
        return redirect(url_for("dashboard"))

    jobs = get_recruiter_jobs(current_user.id)

    job = next(
        (item for item in jobs if item["id"] == job_id),
        None
    )

    if job is None:
        flash("Job not found or access denied.", "error")
        return redirect(url_for("recruiter_dashboard"))

    if request.method == "POST":

        success, message = update_job(
            current_user.id,
            job_id,
            request.form.get("title", ""),
            request.form.get("company", ""),
            request.form.get("category", ""),
            request.form.get("location", ""),
            request.form.get("salary", ""),
            request.form.get("skills", ""),
            request.form.get("description", "")
        )

        if success:
            flash(message, "success")
            return redirect(url_for("recruiter_dashboard"))

        flash(message, "error")

    return render_template("edit_job.html", job=job)

@app.route("/recruiter/update-status/<int:job_id>", methods=["POST"])
@login_required
def change_job_status(job_id):

    if current_user.role != "recruiter":
        flash("Access denied.", "error")
        return redirect(url_for("dashboard"))

    new_status = request.form.get("status", "").strip().lower()

    success, message = update_job_status(
        int(current_user.id),
        job_id,
        new_status
    )

    if success:
        flash(message, "success")
    else:
        flash(message, "error")

    return redirect(url_for("recruiter_dashboard"))

@app.route("/recruiter/delete-job/<int:job_id>", methods=["POST"])
@login_required
def remove_job(job_id):

    if current_user.role != "recruiter":
        flash("Access denied.", "error")
        return redirect(url_for("dashboard"))

    success, message = delete_job(
        current_user.id,
        job_id
    )

    if success:
        flash(message, "success")
    else:
        flash(message, "error")

    return redirect(url_for("recruiter_dashboard"))

@app.route("/dashboard")
@login_required
def dashboard():
    if current_user.role == "student":
        return render_template("dashboard.html", role="student")

    if current_user.role == "recruiter":
        return redirect(url_for("recruiter_dashboard"))

    if current_user.role == "admin":
        return render_template("dashboard.html", role="admin")

    return "Unauthorized role", 403


@app.route("/recruiter/applicants")
@login_required
def recruiter_applicants():
    if current_user.role != "recruiter":
        flash("Recruiter access only.")
        return redirect(url_for("dashboard"))

    applicants = get_recruiter_applicants(
        int(current_user.id)
    )

    return render_template(
        "recruiter_applicants.html",
        applicants=applicants
    )


@app.route(
    "/recruiter/update-application/<int:application_id>",
    methods=["POST"]
)
@login_required
def recruiter_update_application(application_id):
    if current_user.role != "recruiter":
        flash("Recruiter access only.")
        return redirect(url_for("dashboard"))

    new_status = request.form.get("status", "").strip()

    success, message = update_application_status(
        int(current_user.id),
        application_id,
        new_status
    )

    flash(message)

    return redirect(url_for("recruiter_applicants"))



@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if current_user.role != "student":
        return "Student access only", 403

    conn = get_connection()

    if request.method == "POST":
        skills = request.form.get("skills", "").strip()
        education = request.form.get("education", "").strip()
        location = request.form.get("location", "").strip()
        experience = request.form.get("experience", "").strip()

        if (
            len(skills) > 1000
            or len(education) > 200
            or len(location) > 150
            or len(experience) > 500
        ):
            conn.close()
            flash("One or more profile fields exceed the allowed length.", "error")
            return redirect(url_for("profile"))

        conn.execute("""
            UPDATE student_profiles
            SET skills = ?, education = ?, location = ?, experience = ?
            WHERE user_id = ?
        """, (
            skills,
            education,
            location,
            experience,
            int(current_user.id)
        ))

        conn.commit()
        conn.close()

        flash("Your profile was updated successfully!", "success")
        return redirect(url_for("profile"))

    profile_data = conn.execute("""
        SELECT skills, education, location, experience, resume_filename
        FROM student_profiles
        WHERE user_id = ?
    """, (int(current_user.id),)).fetchone()

    conn.close()

    return render_template(
        "profile.html",
        profile=profile_data
    )


    if current_user.role != "student":
        return "Student access only", 403

    conn = get_connection()

    profile_data = conn.execute("""
        SELECT skills, education, location, experience
        FROM student_profiles
        WHERE user_id = ?
    """, (int(current_user.id),)).fetchone()

    conn.close()

    return render_template(
        "profile.html",
        profile=profile_data
    )


@app.route("/profile/upload-resume", methods=["POST"])
@login_required
def upload_resume():
    if current_user.role != "student":
        return "Student access only", 403

    uploaded_file = request.files.get("resume")

    try:
        result = save_resume(uploaded_file, current_user.id)

        conn = get_connection()

        old_profile = conn.execute("""
            SELECT resume_filename
            FROM student_profiles
            WHERE user_id = ?
        """, (int(current_user.id),)).fetchone()

        old_filename = (
            old_profile["resume_filename"]
            if old_profile else ""
        )

        conn.execute("""
            UPDATE student_profiles
            SET resume_filename = ?, skills = ?
            WHERE user_id = ?
        """, (
            result["filename"],
            ", ".join(result["skills"]),
            int(current_user.id)
        ))

        conn.commit()
        conn.close()

        # Delete the previous resume only after saving the new one.
        if old_filename:
            safe_old_filename = os.path.basename(old_filename)

            if safe_old_filename == old_filename:
                old_path = os.path.join(
                    UPLOAD_FOLDER,
                    safe_old_filename
                )

                if os.path.isfile(old_path):
                    os.remove(old_path)

        flash(
            "Resume uploaded successfully! Skills extracted: "
            + (", ".join(result["skills"]) or "No matching skills found."),
            "success"
        )

    except ValueError as error:
        flash(str(error), "error")

    except Exception:
        app.logger.exception("Resume upload failed")
        flash("Resume processing failed. Please try another PDF.", "error")

    return redirect(url_for("profile"))



@app.route("/recommend", methods=["POST"])
def recommend():
    category = request.form.get("category", "All")

    if category not in CATEGORIES:
        flash("Please select a valid category.")
        return redirect(url_for("home"))

    # Automatically use saved skills for logged-in students.
    if current_user.is_authenticated and current_user.role == "student":
        conn = get_connection()

        profile_data = conn.execute("""
            SELECT skills
            FROM student_profiles
            WHERE user_id = ?
        """, (int(current_user.id),)).fetchone()

        conn.close()

        skills_text = profile_data["skills"] if profile_data else ""
        name = current_user.name

        if not skills_text.strip():
            flash("Please update your profile skills or upload your resume first.")
            return redirect(url_for("profile"))

    else:
        # Preserve manual recommendations for visitors.
        name = request.form.get("name", "").strip()
        skills_text = request.form.get("skills", "").strip()

        if not name or len(name) > 50:
            flash("Please enter a valid name.")
            return redirect(url_for("home"))

        if not skills_text or len(skills_text) > 500:
            flash("Please enter your skills.")
            return redirect(url_for("home"))

    student_skills = parse_skills(skills_text)

    if not student_skills:
        flash("Please enter at least one valid skill.")
        return redirect(url_for("home"))

    recommendations = recommend_jobs(student_skills, category)


    conn = get_connection()

    conn.execute("""
        INSERT INTO search_history
        (student_name, student_skills, category)
        VALUES (?, ?, ?)
    """, (name, skills_text, category))

    conn.commit()
    conn.close()

    return render_template(
        "results.html",
        name=name,
        skills=sorted(student_skills),
        recommendations=recommendations,
        category=category
    )


@app.route("/skill-gap")
@login_required
def skill_gap():
    if current_user.role != "student":
        return "Student access only", 403

    conn = get_connection()

    profile_data = conn.execute("""
        SELECT skills
        FROM student_profiles
        WHERE user_id = ?
    """, (int(current_user.id),)).fetchone()

    conn.close()

    skills_text = profile_data["skills"] if profile_data else ""

    student_skills = parse_skills(skills_text)

    if not student_skills:
        flash("Please add your skills to your profile first.")
        return redirect(url_for("profile"))

    recommendations = recommend_jobs(student_skills)

    gaps = analyze_skill_gaps(
        recommendations,
        SKILL_WEIGHTS
    )

    return render_template(
        "skill_gap.html",
        gaps=gaps,
        recommendations=recommendations,
        student_skills=sorted(student_skills)
    )


@app.route("/roadmap")
@login_required
def roadmap():
    if current_user.role != "student":
        return "Student access only", 403

    conn = get_connection()

    profile_data = conn.execute("""
        SELECT skills
        FROM student_profiles
        WHERE user_id = ?
    """, (int(current_user.id),)).fetchone()

    conn.close()

    skills_text = profile_data["skills"] if profile_data else ""
    student_skills = parse_skills(skills_text)

    if not student_skills:
        flash("Please add your skills to your profile first.")
        return redirect(url_for("profile"))

    recommendations = recommend_jobs(student_skills)
    gaps = analyze_skill_gaps(recommendations, SKILL_WEIGHTS)

    learning_roadmap = generate_learning_roadmap(
        gaps,
        max_skills=8
    )

    completed_total = 0
    topic_total = 0

    for item in learning_roadmap:
        progress = get_learning_progress(
            int(current_user.id),
            item["skill"],
            item["topics"]
        )

        item["progress"] = progress
        item["completed_count"] = sum(progress.values())

        completed_total += item["completed_count"]
        topic_total += len(item["topics"])

    overall_progress = (
        int((completed_total / topic_total) * 100 + 0.5)
        if topic_total else 0
    )

    return render_template(
        "roadmap.html",
        roadmap=learning_roadmap,
        overall_progress=overall_progress,
        completed_total=completed_total,
        topic_total=topic_total
    )

@app.route("/roadmap/update", methods=["POST"])
@login_required
def update_roadmap_progress():
    if current_user.role != "student":
        return "Student access only", 403

    skill = request.form.get("skill", "").strip().lower()
    topic = request.form.get("topic", "").strip()
    completed = request.form.get("completed", "")

    if not skill or not topic or completed not in ("0", "1"):
        flash("Invalid learning progress update.")
        return redirect(url_for("roadmap"))

    conn = get_connection()

    profile_data = conn.execute("""
        SELECT skills
        FROM student_profiles
        WHERE user_id = ?
    """, (int(current_user.id),)).fetchone()

    conn.close()

    student_skills = parse_skills(
        profile_data["skills"] if profile_data else ""
    )

    if not student_skills:
        return redirect(url_for("profile"))

    recommendations = recommend_jobs(student_skills)
    gaps = analyze_skill_gaps(recommendations, SKILL_WEIGHTS)

    valid_roadmap = generate_learning_roadmap(gaps, max_skills=8)

    valid_topic = any(
        item["skill"] == skill and topic in item["topics"]
        for item in valid_roadmap
    )

    if not valid_topic:
        flash("This learning topic is not part of your roadmap.")
        return redirect(url_for("roadmap"))

    update_learning_progress(
        int(current_user.id),
        skill,
        topic,
        completed == "1"
    )

    flash("Learning progress updated successfully.")
    return redirect(url_for("roadmap"))

@app.route("/jobs")
def jobs():
    return render_template(
        "jobs.html",
        jobs=get_all_jobs()
    )


@app.route("/job/<int:job_id>")
def job_details(job_id):
    conn = get_connection()

    row = conn.execute(
        "SELECT * FROM jobs WHERE id = ?",
        (job_id,)
    ).fetchone()

    conn.close()

    if not row:
        return "Job not found", 404

    job = dict(row)
    job["skills"] = json.loads(job["skills"])

    return render_template(
        "jobs.html",
        jobs=[job],
        single_job=True
    )

@app.route("/apply/<int:job_id>", methods=["POST"])
@login_required
def apply_job(job_id):
    if current_user.role != "student":
        flash("Only students can apply for jobs.")
        return redirect(url_for("jobs"))

    success, message = apply_for_job(
        int(current_user.id),
        job_id
    )

    flash(message)
    return redirect(url_for("job_details", job_id=job_id))


@app.route("/my-applications")
@login_required
def my_applications():
    if current_user.role != "student":
        flash("Access denied. Student account required.")
        return redirect(url_for("dashboard"))

    applications = get_student_applications(
        int(current_user.id)
    )

    return render_template(
        "my_applications.html",
        applications=applications
    )


@app.route("/resume-analysis")
@login_required
def resume_analysis():
    if current_user.role != "student":
        flash("This feature is available to students only.", "warning")
        return redirect(url_for("dashboard"))

    try:
        analysis = analyze_student_resume(current_user.id)
        return render_template(
            "resume_analysis.html",
            analysis=analysis
        )
    except ValueError as error:
        flash(str(error), "warning")
        return redirect(url_for("profile"))

if __name__ == "__main__":
    url = "http://127.0.0.1:5000/"

    threading.Timer(
        1.5,
        lambda: webbrowser.open(url)
    ).start()

    app.run(debug=True, use_reloader=False)

