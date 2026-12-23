# CareerMatch – AI-Based Job Recommendation and Career Guidance System

## 1. Project Overview

CareerMatch is a web-based job recommendation and career guidance system developed using Python, Flask, SQLite, HTML and CSS.

The platform helps students discover relevant job opportunities based on their skills, analyze resumes, identify skill gaps and follow personalized learning roadmaps. Recruiters can publish job vacancies, manage job listings and review student applications.

The system uses content-based skill matching to calculate job compatibility percentages and rank job opportunities.

## 2. Project Objectives

- Recommend suitable jobs based on student skills.
- Analyze uploaded resumes and extract relevant skills.
- Calculate job matching percentages.
- Identify matched and missing skills.
- Provide skill-gap analysis and learning recommendations.
- Track student job applications.
- Allow recruiters to manage job listings and applicants.
- Help students plan their career development.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML5, CSS3 |
| Backend | Python, Flask |
| Database | SQLite |
| Template Engine | Jinja2 |
| Authentication | Flask-Login |
| CSRF Protection | Flask-WTF |
| Resume Processing | pypdf |
| Environment Configuration | python-dotenv |
| Development Environment | Visual Studio Code |

## 4. Main Features

### Student Module
1. Student registration and login.
2. Student profile management.
3. Resume PDF upload.
4. Resume text extraction and skill detection.
5. Resume-based job matching.
6. Personalized job recommendations.
7. Job search and job details.
8. Job application submission.
9. Application status tracking.
10. Skill-gap analysis.
11. Personalized learning roadmap.
12. Learning progress tracking.

### Recruiter Module
1. Recruiter registration and login.
2. Recruiter dashboard.
3. Job posting.
4. Edit and delete job listings.
5. Activate, pause and close job listings.
6. View student applicants.
7. Update application statuses.
8. Recruiter dashboard statistics.

## 5. Recommendation Algorithm

CareerMatch uses content-based skill matching.

The system compares the student's skills with the required skills of each job.

**Formula:**

Match Percentage = (Number of Matched Skills / Total Required Skills) × 100

Jobs are ranked in descending order of matching percentages.

Example:

Student skills:
- Python
- SQL
- HTML
- CSS
- JavaScript

Required skills:
- HTML
- CSS
- JavaScript
- Python
- SQL

Matching percentage = (5 / 5) × 100 = 100%.

The system also displays matched skills and missing skills to help students understand their job compatibility.

## 6. Resume Analysis

Students can upload PDF resumes.

The application:
- Extracts text from PDF files.
- Identifies skills using predefined skill keywords and aliases.
- Compares detected skills with available job requirements.
- Displays job match percentages.
- Shows matched and missing skills.

Resume uploads are subject to file validation and size restrictions.

## 7. Skill Gap Analysis and Learning Roadmap

The Skill Gap Analysis module identifies skills missing from relevant job requirements and prioritizes important skill gaps.

The Learning Roadmap module provides learning topics for identified skills and allows students to:
- View recommended learning topics.
- Mark topics as completed.
- Mark completed topics as pending.
- Track learning progress.

## 8. Database Design

CareerMatch uses SQLite.

Main database tables include:

- **users:** Student and recruiter account information.
- **student_profiles:** Student profile details and skills.
- **jobs:** Job listings and recruiter ownership.
- **applications:** Student job application records and statuses.
- **search_history:** Student job search history.

## 9. Project Structure

```text
Job_Recommendation_System/
│
├── app.py
├── database.py
├── auth_service.py
├── job_service.py
├── application_service.py
├── recruiter_application_service.py
├── resume_service.py
├── resume_analysis_service.py
├── skill_gap_service.py
├── roadmap_service.py
├── learning_progress_service.py
├── requirements.txt
├── README.md
├── PROJECT_REPORT.md
├── .env
├── .gitignore
│
├── templates/
├── static/
├── uploads/
├── jobs.db
└── .venv/
```

## 10. Installation and Execution

### Step 1: Open the project directory

```powershell
cd D:\Job_Recommendation_System
```

### Step 2: Create a virtual environment

```powershell
python -m venv .venv
```

### Step 3: Activate the environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### Step 5: Initialize the database

```powershell
python -c "from database import initialize_database; initialize_database(); print('Database initialized')"
```

### Step 6: Run the application

```powershell
python app.py
```

### Step 7: Open the application

```text
http://127.0.0.1:5000/
```

## 11. Security Features

- Password hashing.
- Login-required route protection.
- Student and recruiter role-based access.
- CSRF protection for forms.
- File type and upload size validation.
- Recruiter ownership checks for job management.
- Duplicate job application prevention.
- Job status validation.

## 12. Current Limitations

- Job recommendations depend on skill matching rather than a trained machine learning model.
- Resume skill extraction uses predefined keywords and aliases.
- Job listings are maintained within the application's database rather than retrieved from live job portals.
- The application is currently intended for local academic demonstration and requires additional production deployment hardening.

## 13. Future Enhancements

- Advanced machine learning-based job recommendations.
- Improved resume parsing and semantic skill extraction.
- Integration with verified external job portals.
- Email notifications for application status updates.
- Cloud deployment and scalable database support.
- Advanced recruiter analytics.

## 14. Conclusion

CareerMatch provides an integrated platform for job recommendations, resume analysis, skill-gap identification, learning progress tracking and recruitment management.

It demonstrates how Python and Flask can be used to develop a practical career guidance application that connects students with job opportunities and supports recruiters in managing recruitment activities.

**Project Name:** CareerMatch – AI-Based Job Recommendation and Career Guidance System

**Project Type:** Final-Year Academic Project

**Domain:** Web Development / Career Guidance / Recruitment Management