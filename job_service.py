
from database import get_connection
import json


def create_job(recruiter_id, title, company, category,
               location, salary, skills, description):

    title = title.strip()
    company = company.strip()
    category = category.strip()
    location = location.strip()
    salary = salary.strip()
    description = description.strip()

    if not all([
        title, company, category,
        location, salary, description, skills
    ]):
        return False, "All job fields are required."

    if (
        len(title) > 150
        or len(company) > 150
        or len(category) > 100
        or len(location) > 150
        or len(salary) > 100
        or len(description) > 3000
    ):
        return False, "One or more fields exceed the allowed length."

    skill_list = [
        skill.strip().lower()
        for skill in skills.split(",")
        if skill.strip()
    ]

    if not skill_list or len(skill_list) > 30:
        return False, "Enter between 1 and 30 skills."

    conn = get_connection()

    try:
        cursor = conn.execute("""
            INSERT INTO jobs (
                title, company, category, location,
                salary, skills, description,
                recruiter_id, status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'active')
        """, (
            title,
            company,
            category,
            location,
            salary,
            json.dumps(skill_list),
            description,
            recruiter_id
        ))

        job_id = cursor.lastrowid
        conn.commit()

        return True, job_id

    except Exception:
        conn.rollback()
        return False, "Unable to create job."

    finally:
        conn.close()


def get_recruiter_jobs(recruiter_id):

    conn = get_connection()

    rows = conn.execute("""
        SELECT *
        FROM jobs
        WHERE recruiter_id = ?
        ORDER BY id DESC
    """, (recruiter_id,)).fetchall()

    conn.close()

    jobs = []

    for row in rows:
        job = dict(row)
        job["skills"] = json.loads(job["skills"])
        jobs.append(job)

    return jobs


def update_job(recruiter_id, job_id, title, company, category,
               location, salary, skills, description):

    title = title.strip()
    company = company.strip()
    category = category.strip()
    location = location.strip()
    salary = salary.strip()
    description = description.strip()

    if not all([
        title, company, category,
        location, salary, description, skills
    ]):
        return False, "All job fields are required."

    if (
        len(title) > 150
        or len(company) > 150
        or len(category) > 100
        or len(location) > 150
        or len(salary) > 100
        or len(description) > 3000
    ):
        return False, "One or more fields exceed the allowed length."

    skill_list = [
        skill.strip().lower()
        for skill in skills.split(",")
        if skill.strip()
    ]

    if not skill_list or len(skill_list) > 30:
        return False, "Enter between 1 and 30 skills."

    conn = get_connection()

    try:
        cursor = conn.execute("""
            UPDATE jobs
            SET title = ?, company = ?, category = ?,
                location = ?, salary = ?, skills = ?,
                description = ?
            WHERE id = ? AND recruiter_id = ?
        """, (
            title,
            company,
            category,
            location,
            salary,
            json.dumps(skill_list),
            description,
            job_id,
            recruiter_id
        ))

        conn.commit()

        if cursor.rowcount == 0:
            return False, "Job not found or access denied."

        return True, "Job updated successfully."

    finally:
        conn.close()


def delete_job(recruiter_id, job_id):

    conn = get_connection()

    try:
        cursor = conn.execute("""
            DELETE FROM jobs
            WHERE id = ? AND recruiter_id = ?
        """, (job_id, recruiter_id))

        conn.commit()

        if cursor.rowcount == 0:
            return False, "Job not found or access denied."

        return True, "Job deleted successfully."

    finally:
        conn.close()

def update_job_status(recruiter_id, job_id, new_status):

    allowed_statuses = {"active", "paused", "closed"}

    if new_status not in allowed_statuses:
        return False, "Invalid job status."

    conn = get_connection()

    try:
        cursor = conn.execute("""
            UPDATE jobs
            SET status = ?
            WHERE id = ? AND recruiter_id = ?
        """, (
            new_status,
            job_id,
            recruiter_id
        ))

        conn.commit()

        if cursor.rowcount == 0:
            return False, "Job not found or access denied."

        return True, "Job status updated successfully."

    finally:
        conn.close()

def get_recruiter_dashboard_stats(recruiter_id):
    conn = get_connection()

    try:
        row = conn.execute("""
            SELECT
                COUNT(*) AS total_jobs,
                SUM(CASE WHEN status = 'active' THEN 1 ELSE 0 END) AS active_jobs,
                SUM(CASE WHEN status = 'paused' THEN 1 ELSE 0 END) AS paused_jobs,
                SUM(CASE WHEN status = 'closed' THEN 1 ELSE 0 END) AS closed_jobs
            FROM jobs
            WHERE recruiter_id = ?
        """, (recruiter_id,)).fetchone()

        applications = conn.execute("""
            SELECT COUNT(*) AS total_applications
            FROM applications a
            JOIN jobs j ON a.job_id = j.id
            WHERE j.recruiter_id = ?
        """, (recruiter_id,)).fetchone()

        return {
            "total_jobs": row["total_jobs"] or 0,
            "active_jobs": row["active_jobs"] or 0,
            "paused_jobs": row["paused_jobs"] or 0,
            "closed_jobs": row["closed_jobs"] or 0,
            "total_applications": applications["total_applications"] or 0
        }

    finally:
        conn.close()