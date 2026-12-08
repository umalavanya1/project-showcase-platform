# Project Showcase Platform

A Flask-based web application for submitting, reviewing, grading, and showcasing student academic projects. It supports role-based workflows for students and faculty, email verification, project status audit tracking, and a public showcase for browsing projects.

## Features

- **User Authentication & Verification** (`authenticate.py`)
  - Student and faculty registration validated against institutional `students` and `faculty` records.
  - Email confirmation and resend-confirmation flows powered by `Flask-Mail` and `itsdangerous`.
  - Session management with `Flask-Login` and password hashing with `Flask-Bcrypt`.
  - Forgot-password and token-based password reset.
- **Student Workflow** (`student.py`)
  - Submit individual or group projects (`/get_project`) with category, abstract, description, and thumbnail.
  - View personal/assigned projects (`/myProject`) and update project details (`/update_project/<project_id>`).
- **Faculty Workflow** (`faculty.py`)
  - Dedicated faculty dashboard (`/faculty_dashboard`) with project search (`/search_dashboard`).
  - Inspect project submissions (`/show_project/<project_id>`), update approval status with audit logs (`/update_status/<project_id>`), and assign grades (`/grade_project/<project_id>`).
- **Public Showcase** (`projects.py`)
  - Browse all showcased projects (`/all_projects`), view full project details (`/view_project/<project_id>`), search (`/search`), and inspect status update timelines (`/status_updates/<project_id>`).

## Tech Stack

- **Backend:** Python, Flask 3.1, Flask-SQLAlchemy, Flask-Login, Flask-Bcrypt, Flask-Mail, Flask-CORS
- **Database:** SQLite (`sqlite:///project_showcase.db`)
- **Frontend:** Jinja2 HTML templates, CSS, JavaScript

## Architecture & Diagrams

### Application Architecture

```mermaid
flowchart TD
    Client["Browser (Jinja2 Templates & Static Assets)"] --> App["Flask App (app.py)"]

    subgraph Blueprints
        Auth["authenticate.py (/register, /login, /confirm_email, /reset_password)"]
        Student["student.py (/myProject, /get_project, /update_project)"]
        Faculty["faculty.py (/faculty_dashboard, /update_status, /grade_project)"]
        Projects["projects.py (/all_projects, /view_project, /search, /status_updates)"]
    end

    App --> Auth
    App --> Student
    App --> Faculty
    App --> Projects

    Auth --> Mail["Flask-Mail (SMTP)"]
    Auth --> Login["Flask-Login & Flask-Bcrypt"]
    Blueprints --> ORM["Flask-SQLAlchemy (models.py)"]
    ORM --> DB[("SQLite (project_showcase.db)")]
```

### Project Submission & Review Workflow

```mermaid
flowchart LR
    A["Register & Confirm Email"] --> B["Student Login"]
    B --> C["Submit Project (/get_project)"]
    C --> D["Status: Pending Approval"]
    D --> E["Faculty Review (/faculty_dashboard)"]
    E --> F["Update Status (/update_status) & Audit Log"]
    E --> G["Assign Grade (/grade_project)"]
    F --> H["Public Showcase (/all_projects) & Timeline (/status_updates)"]
```

### Database Schema

```mermaid
erDiagram
    users {
        string user_id PK
        string name
        string email
        string role
        string department
        boolean is_active
    }
    passwordreset {
        int passwordreset_id PK
        string user_id FK
        string token
        datetime expires_at
    }
    category {
        int category_id PK
        string category_name
        string category_description
    }
    projects {
        int project_id PK
        string title
        string student_id FK
        string faculty_id FK
        int category_id FK
        string status
        string project_type
        float grade_points
    }
    audit {
        int record_id PK
        int project_id FK
        string status
        string updated_by FK
        text reason
    }
    students {
        string student_id PK
        string name
        string email
        string department
        boolean is_active
    }
    faculty {
        string faculty_id PK
        string name
        string email
        string department
        boolean is_active
    }
    student_project_mapping {
        int mapping_id PK
        string student_id FK
        int project_id
    }

    users ||--o{ passwordreset : "requests"
    users ||--o{ projects : "submits"
    users ||--o{ projects : "reviews"
    users ||--o{ audit : "logs"
    category ||--o{ projects : "categorizes"
    projects ||--o{ audit : "tracks"
    students ||--o{ student_project_mapping : "assigned"
```

## Project Structure

```text
├── app.py               # Application factory, configuration, and blueprint registration
├── models.py            # SQLAlchemy models (User, Project, Category, Audit, Student, Faculty, etc.)
├── authenticate.py      # Authentication, registration, email confirmation, and password reset routes
├── student.py           # Student project submission and management routes
├── faculty.py           # Faculty review, status update, and grading routes
├── projects.py          # Public project showcase, search, and timeline routes
├── requirements.txt     # Python dependencies
├── templates/           # Jinja2 HTML templates
└── static/              # CSS, JavaScript, and image assets
```

## Setup & Running Locally

1. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS / Linux
   source venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables:**
   Create a `.env` file in the project root with the required settings:
   ```env
   SECRET_KEY=your-secret-key
   SECURITY_PASSWORD_SALT=your-password-salt
   MAIL_SERVER=smtp.example.com
   MAIL_PORT=587
   MAIL_USE_TLS=True
   MAIL_USE_SSL=False
   MAIL_USERNAME=your-email@example.com
   MAIL_PASSWORD=your-email-password
   MAIL_DEFAULT_SENDER=your-email@example.com
   MAIL_DEBUG=True
   WTF_CSRF_ENABLED=True
   ```
   > `MAIL_SERVER`, `MAIL_USERNAME`, `MAIL_PASSWORD`, and `SECRET_KEY` are required on startup.

4. **Run the application:**
   ```bash
   python app.py
   ```
   On startup, `db.create_all()` creates the SQLite database tables if they do not already exist, and the Flask development server starts in debug mode.
