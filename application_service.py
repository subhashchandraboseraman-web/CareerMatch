from database import get_connection


def apply_for_job(student_id, job_id):

    conn = get_connection()

    try:
        # Confirm that the user is a student
        student = conn.execute("""
            SELECT id
            FROM users
            WHERE id = ? AND role = 'student'
        """, (student_id,)).fetchone()

        if not student:
            return False, "Only students can apply for jobs."

        # Confirm that the job exists and is active
        job = conn.execute("""
            SELECT id
            FROM jobs
            WHERE id = ? AND status = 'active'
        """, (job_id,)).fetchone()

        if not job:
            return False, "Job not found or no longer accepting applications."

        # Insert application
        conn.execute("""
            INSERT INTO applications (student_id, job_id)
            VALUES (?, ?)
        """, (student_id, job_id))

        conn.commit()

        return True, "Application submitted successfully."

    except Exception as error:
        conn.rollback()

        if "UNIQUE constraint failed" in str(error):
            return False, "You have already applied for this job."

        return False, "Unable to submit application."

    finally:
        conn.close()


def get_student_applications(student_id):

    conn = get_connection()

    rows = conn.execute("""
        SELECT
            applications.id,
            applications.job_id,
            applications.status,
            applications.applied_at,
            jobs.title,
            jobs.company,
            jobs.location,
            jobs.salary
        FROM applications
        JOIN jobs ON applications.job_id = jobs.id
        WHERE applications.student_id = ?
        ORDER BY applications.applied_at DESC
    """, (student_id,)).fetchall()

    conn.close()

    return [dict(row) for row in rows]