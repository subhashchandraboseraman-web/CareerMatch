
LEARNING_RESOURCES = {
    "sql": {
        "duration": 7,
        "topics": [
            "Database fundamentals",
            "SELECT, WHERE and ORDER BY",
            "JOINs and subqueries",
            "GROUP BY and aggregate functions",
            "Practice SQL problems"
        ]
    },
    "pandas": {
        "duration": 7,
        "topics": [
            "Python Pandas introduction",
            "Series and DataFrames",
            "Data cleaning and filtering",
            "Grouping and aggregation",
            "Practice with datasets"
        ]
    },
    "linux": {
        "duration": 5,
        "topics": [
            "Linux fundamentals",
            "File and directory commands",
            "Permissions and ownership",
            "Process management",
            "Shell command practice"
        ]
    },
    "docker": {
        "duration": 5,
        "topics": [
            "Container fundamentals",
            "Docker images and containers",
            "Dockerfile creation",
            "Port mapping and volumes",
            "Build and run a container"
        ]
    },
    "scikit-learn": {
        "duration": 7,
        "topics": [
            "Introduction to machine learning",
            "Data preprocessing",
            "Training machine learning models",
            "Model evaluation",
            "Build a small ML project"
        ]
    },
    "tensorflow": {
        "duration": 7,
        "topics": [
            "TensorFlow fundamentals",
            "Tensors and operations",
            "Building neural networks",
            "Model training",
            "Build a simple prediction model"
        ]
    },
    "statistics": {
        "duration": 5,
        "topics": [
            "Descriptive statistics",
            "Mean, median and mode",
            "Probability fundamentals",
            "Distributions and variance",
            "Practice statistical problems"
        ]
    },
    "cybersecurity": {
        "duration": 7,
        "topics": [
            "Cybersecurity fundamentals",
            "Common security threats",
            "Network security basics",
            "Authentication and access control",
            "Security best practices"
        ]
    },
    "networking": {
        "duration": 5,
        "topics": [
            "Computer networking fundamentals",
            "IP addresses and subnetting",
            "DNS and DHCP",
            "TCP and UDP",
            "Networking practice"
        ]
    },
    "deep learning": {
        "duration": 7,
        "topics": [
            "Neural network fundamentals",
            "Activation functions",
            "Forward and backward propagation",
            "Training deep learning models",
            "Build a small deep learning project"
        ]
    },
    "excel": {
        "duration": 5,
        "topics": [
            "Excel fundamentals",
            "Formulas and functions",
            "Sorting and filtering",
            "Pivot tables",
            "Data analysis practice"
        ]
    },
    "power bi": {
        "duration": 7,
        "topics": [
            "Power BI introduction",
            "Importing and transforming data",
            "Data modeling",
            "Creating dashboards",
            "Build an interactive report"
        ]
    }
}


def generate_learning_roadmap(gaps, max_skills=8):
    roadmap = []
    current_day = 1

    for gap in gaps[:max_skills]:
        skill = gap["skill"].lower()

        resource = LEARNING_RESOURCES.get(
            skill,
            {
                "duration": 5,
                "topics": [
                    f"Introduction to {skill}",
                    f"Learn the fundamentals of {skill}",
                    f"Practice {skill}",
                    f"Build a small project using {skill}"
                ]
            }
        )

        duration = resource["duration"]

        roadmap.append({
            "skill": skill,
            "priority": gap["priority"],
            "frequency": gap["frequency"],
            "start_day": current_day,
            "end_day": current_day + duration - 1,
            "duration": duration,
            "topics": resource["topics"]
        })

        current_day += duration

    return roadmap
