
import os

from database import get_connection
from resume_service import (
    UPLOAD_FOLDER,
    extract_resume_text,
    detect_skills,
    calculate_skill_match,
)


def analyze_student_resume(user_id):
    conn = get_connection()

    try:
        profile = conn.execute("""
            SELECT resume_filename
            FROM student_profiles
            WHERE user_id = ?
        """, (int(user_id),)).fetchone()

        if not profile or not profile["resume_filename"]:
            raise ValueError("Please upload your resume first.")

        filename = os.path.basename(profile["resume_filename"])
        file_path = os.path.join(UPLOAD_FOLDER, filename)

        if not os.path.isfile(file_path):
            raise ValueError("Uploaded resume file was not found. Please upload it again.")

        resume_text = extract_resume_text(file_path)

        if not resume_text:
            raise ValueError("Unable to extract readable text from your resume.")

        resume_skills = detect_skills(resume_text)

        if not resume_skills:
            raise ValueError("No recognized skills found in your resume.")

        jobs = conn.execute("""
            SELECT id, title, company, category,
                   location, salary, skills, description
            FROM jobs
            WHERE status = 'active'
            ORDER BY id DESC
        """).fetchall()

        results = []

        for job in jobs:
            match = calculate_skill_match(
                resume_skills,
                job["skills"]
            )

            results.append({
                "id": job["id"],
                "title": job["title"],
                "company": job["company"],
                "category": job["category"],
                "location": job["location"],
                "salary": job["salary"],
                "description": job["description"],
                "matched_skills": match["matched_skills"],
                "missing_skills": match["missing_skills"],
                "match_percentage": match["match_percentage"],
            })

        results.sort(
            key=lambda item: item["match_percentage"],
            reverse=True
        )

        return {
            "resume_skills": resume_skills,
            "total_jobs": len(results),
            "results": results,
        }

    finally:
        conn.close()
