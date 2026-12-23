from database import get_connection


def get_learning_progress(student_id, skill, topics):
    conn = get_connection()

    progress = {}

    for topic in topics:
        row = conn.execute("""
            SELECT completed
            FROM learning_progress
            WHERE student_id = ?
              AND skill = ?
              AND topic = ?
        """, (student_id, skill, topic)).fetchone()

        progress[topic] = bool(row["completed"]) if row else False

    conn.close()

    return progress


def update_learning_progress(student_id, skill, topic, completed):
    conn = get_connection()

    conn.execute("""
        INSERT INTO learning_progress
            (student_id, skill, topic, completed, completed_at)
        VALUES (?, ?, ?, ?, 
            CASE WHEN ? = 1 THEN CURRENT_TIMESTAMP ELSE NULL END
        )
        ON CONFLICT(student_id, skill, topic)
        DO UPDATE SET
            completed = excluded.completed,
            completed_at = excluded.completed_at
    """, (
        student_id,
        skill,
        topic,
        int(completed),
        int(completed)
    ))

    conn.commit()
    conn.close()