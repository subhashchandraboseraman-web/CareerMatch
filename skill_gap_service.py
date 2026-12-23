
from collections import Counter


def analyze_skill_gaps(recommendations, skill_weights):
    skill_frequency = Counter()

    for job in recommendations:
        for skill in job.get("missing_skills", []):
            skill_frequency[skill] += 1

    gaps = []

    for skill, frequency in skill_frequency.items():
        weight = skill_weights.get(skill, 1)

        gaps.append({
            "skill": skill,
            "frequency": frequency,
            "weight": weight,
            "priority": frequency * weight
        })

    gaps.sort(
        key=lambda item: (
            item["priority"],
            item["frequency"]
        ),
        reverse=True
    )

    return gaps
