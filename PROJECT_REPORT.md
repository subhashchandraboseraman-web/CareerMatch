# CAREERMATCH
## AI-Based Job Recommendation and Career Guidance System

**Project Type:** Final-Year Academic Project  
**Domain:** Web Development, Career Guidance and Recruitment Management  
**Technologies:** Python, Flask, SQLite, HTML5, CSS3  
**Development Environment:** Visual Studio Code

---

## 1. Abstract

CareerMatch is a web-based job recommendation and career guidance platform developed using Python and Flask. It helps students discover suitable job opportunities based on their technical skills, analyze resumes, identify skill gaps and follow personalized learning roadmaps.

The application provides student and recruiter authentication with role-based access. Students can manage their profiles, upload PDF resumes, receive skill-based job recommendations, apply for jobs and monitor application statuses.

Recruiters can publish job vacancies, edit and manage job listings, view applicants and update application statuses.

The recommendation engine uses content-based skill matching to calculate compatibility percentages and rank job opportunities. The platform aims to simplify job discovery and support students in planning their careers.

## 2. Introduction

Finding suitable employment opportunities is a major challenge for students and fresh graduates. Students may possess technical skills but often struggle to identify job roles that match their abilities and understand which additional skills they need.

Recruiters also need an organized way to publish vacancies and manage applications.

CareerMatch addresses these challenges through an integrated platform that connects job recommendations, resume analysis, skill-gap identification, learning progress tracking and recruitment management.

## 3. Problem Statement

Traditional job searching requires students to manually examine job descriptions and compare their skills with job requirements.

Students may not clearly understand:
- Which job roles match their existing skills.
- Which technical skills are missing.
- How to improve their employability.
- How to track submitted job applications.

Recruiters also require a centralized platform to manage vacancies and review applicants.

Therefore, a web-based system is proposed to automate skill comparison and provide integrated career guidance and recruitment management features.

## 4. Objectives

- Develop a web-based job recommendation platform.
- Implement student and recruiter registration and login.
- Allow students to maintain their professional profiles.
- Support PDF resume uploading and skill extraction.
- Calculate job matching percentages.
- Display matched and missing skills.
- Provide skill-gap analysis.
- Generate personalized learning roadmaps.
- Allow students to apply for jobs and track application statuses.
- Enable recruiters to manage job vacancies and applicants.
- Implement secure access controls for different user roles.

## 5. Existing System

In traditional job searching:
- Students manually search job portals.
- Job requirements must be compared manually.
- Identifying missing skills can be difficult.
- Resume skills may need to be reviewed manually.
- Application tracking may involve multiple platforms.
- Recruiters may manage applicants using separate tools.

## 6. Proposed System

CareerMatch provides an integrated student and recruiter platform.

Students can register, log in, manage profiles, upload resumes, receive recommendations, analyze skill gaps, follow learning roadmaps and apply for jobs.

Recruiters can register, log in, post jobs, edit or delete their own listings, change job statuses, view applicants and update application statuses.

The system stores information in an SQLite database and uses a content-based recommendation algorithm to compare student skills with job requirements.

## 7. Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML5, CSS3 |
| Backend | Python |
| Web Framework | Flask |
| Database | SQLite |
| Template Engine | Jinja2 |
| Authentication | Flask-Login |
| CSRF Protection | Flask-WTF |
| Resume Processing | pypdf |
| Configuration | python-dotenv |
| Development Environment | Visual Studio Code |

## 8. System Modules

### 8.1 Student Authentication Module
Provides student registration, login and logout functionality. Passwords are stored using secure password hashing.

### 8.2 Recruiter Authentication Module
Allows recruiters to register and access recruiter-specific functionality through role-based access control.

### 8.3 Student Profile Module
Allows students to maintain their personal information, education, location, experience and technical skills.

### 8.4 Resume Upload and Analysis Module
Allows students to upload PDF resumes. The system extracts resume text and identifies relevant skills using predefined keywords and aliases.

### 8.5 Job Recommendation Module
Compares student skills with job requirements and ranks available opportunities according to compatibility.

### 8.6 Job Exploration Module
Displays available jobs, job descriptions, companies, locations, salaries and required skills.

### 8.7 Skill Gap Analysis Module
Identifies missing skills from relevant job requirements and prioritizes skills that students can improve.

### 8.8 Learning Roadmap Module
Provides learning topics for identified skill gaps. Students can mark topics as completed or pending and monitor their learning progress.

### 8.9 Job Application Module
Allows students to apply for active job listings and view their application statuses. Duplicate applications are prevented.

### 8.10 Recruiter Dashboard Module
Displays recruiter job statistics, including total, active, paused and closed jobs, along with application counts.

### 8.11 Applicant Management Module
Allows recruiters to view applicants for their vacancies and update application statuses such as Pending, Shortlisted, Rejected and Hired.

## 9. System Architecture

CareerMatch follows a layered web application architecture.

1. **Presentation Layer:** HTML templates and CSS provide the user interface.
2. **Application Layer:** Flask handles routing, authentication, validation and business logic.
3. **Service Layer:** Python service modules handle authentication, job recommendations, resume processing, applications and learning progress.
4. **Data Layer:** SQLite stores users, profiles, jobs, applications, search history and learning progress.

## 10. Recommendation Algorithm

CareerMatch uses content-based skill matching.

The system normalizes skill names and compares student skills with required job skills.

**Formula:**

Match Percentage = (Number of Matched Required Skills / Total Required Skills) × 100

**Example:**

Student skills:
- Python
- SQL
- HTML
- CSS
- JavaScript

Required Full Stack Developer skills:
- HTML
- CSS
- JavaScript
- Python
- SQL

Matched skills = 5  
Total required skills = 5

Match Percentage = (5 / 5) × 100 = 100%

Jobs are ranked in descending order of their matching percentages. The system also displays matched and missing skills.

## 11. Database Design

CareerMatch uses SQLite for persistent storage.

| Table | Purpose |
|---|---|
| users | Stores student and recruiter accounts |
| student_profiles | Stores student profile information |
| jobs | Stores job listings and recruiter ownership |
| applications | Stores student applications and statuses |
| search_history | Stores job search history |
| learning_progress | Stores completed and pending learning topics |

The application uses database relationships to associate students with profiles and applications, and recruiters with their job listings.

## 12. Security Features

The application implements:
- Password hashing.
- Login-required route protection.
- Role-based student and recruiter access.
- CSRF protection for forms.
- Resume file type and size validation.
- Recruiter ownership checks for job management.
- Job status validation.
- Duplicate application prevention.

## 13. Testing and Results

The following functional workflows have been tested during development:

| Test Case | Expected Result | Status |
|---|---|---|
| Student registration | Student account created | PASS |
| Student login | Student dashboard accessible | PASS |
| Recruiter registration and login | Recruiter dashboard accessible | PASS |
| Profile update | Updated details persist | PASS |
| Resume upload | Valid PDF accepted | PASS |
| Resume analysis | Skills and job matches displayed | PASS |
| Job recommendations | Ranked jobs displayed | PASS |
| Skill-gap analysis | Missing skills identified | PASS |
| Learning roadmap | Progress updates persist | PASS |
| Job application | Application recorded | PASS |
| Duplicate application | Duplicate prevented | PASS |
| Recruiter job management | Job operations work | PASS |
| Applicant management | Application statuses update | PASS |
| Unauthorized access | Restricted access enforced | PASS |

These results reflect manual and automated development checks. A separate complete automated regression test suite should be run before final submission.

## 14. Current Limitations

- Job recommendations use predefined skill matching rather than a trained machine learning model.
- Resume skill extraction depends on predefined keywords and aliases.
- Job listings are maintained in the application's database and are not automatically synchronized with external job portals.
- The application is currently intended for local academic demonstration and requires further production deployment hardening.

## 15. Future Enhancements

- Semantic resume parsing using advanced NLP.
- Machine learning-based job recommendation models.
- Integration with verified external job portals.
- Email notifications for application status updates.
- Advanced recruiter analytics and reporting.
- Cloud deployment and scalable database support.
- Enhanced resume scoring and career guidance.

## 16. Conclusion

CareerMatch provides an integrated web-based platform for job recommendations, resume analysis, skill-gap identification, personalized learning and recruitment management.

The project demonstrates how Python, Flask and SQLite can be used to develop a practical application that helps students discover relevant job opportunities and improve their skills while enabling recruiters to manage job vacancies and applicants.

The completed application provides a foundation for further development into a more advanced career guidance and recruitment platform.

---

**Project Name:** CareerMatch – AI-Based Job Recommendation and Career Guidance System

**Project Type:** Final-Year Academic Project

**Project Status:** Core application implemented and functional workflows verified.