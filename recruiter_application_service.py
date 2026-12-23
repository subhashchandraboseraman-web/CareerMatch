
from database import get_connection


ALLOWED_APPLICATION_STATUSES = {
    "Pending",
    "Shortlisted",
    "Rejected",
    "Hired"
}


def get_recruiter_applicants(recruiter_id):
    conn = get_connection()

    try:
        rows = conn.execute("""
            SELECT
                applications.id AS application_id,
                applications.status,
                applications.applied_at,
                users.id AS student_id,
                users.name AS student_name,
                users.email AS student_email,
                jobs.id AS job_id,
                jobs.title AS job_title,
                student_profiles.skills,
                student_profiles.education,
                student_profiles.location,
                student_profiles.experience
            FROM applications
            JOIN jobs
                ON applications.job_id = jobs.id
            JOIN users
                ON applications.student_id = users.id
            LEFT JOIN student_profiles
                ON student_profiles.user_id = users.id
            WHERE jobs.recruiter_id = ?
            ORDER BY applications.applied_at DESC
        """, (recruiter_id,)).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()


def update_application_status(
    recruiter_id,
    application_id,
    new_status
):
    if new_status not in ALLOWED_APPLICATION_STATUSES:
        return False, "Invalid application status."

    conn = get_connection()

    try:
        result = conn.execute("""
            UPDATE applications
            SET status = ?
            WHERE id = ?
            AND EXISTS (
                SELECT 1
                FROM jobs
                WHERE jobs.id = applications.job_id
                AND jobs.recruiter_id = ?
            )
        """, (
            new_status,
            application_id,
            recruiter_id
        ))

        conn.commit()

        if result.rowcount == 0:
            return False, "Application not found or access denied."

        return True, "Application status updated successfully."

    except Exception:
        conn.rollback()
        return False, "Unable to update application status."

    finally:
        conn.close()
