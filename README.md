# EduFlex

EduFlex is a Django-based learning platform for courses, quizzes, and student progress tracking, featuring a clean, warm, and responsive interface styled with Tailwind CSS.

## Current Features

- **Custom user model & authentication (`accounts`)**
  - Roles: `etudiant`, `enseignant`, and `admin`
  - Registration, login, and logout flows (`/accounts/inscription/`, `/accounts/connexion/`, `/accounts/deconnexion/`)
- **Course data model (`courses`)**
  - Structured as `Cours` → `Section` → `Module` → `Contenu` (text, PDF, video URL)
  - `Inscription` tracking student enrollments, consulted modules, and calculated completion percentage
- **Quiz data model (`quizzes`)**
  - `Quiz`, `Question` (single or multiple choice), `Option`, and `Tentative`
- **Dynamic home page (`/`)**
  - Live database statistics (published courses, teachers, students, quizzes)
  - Personalized progress cards for signed-in students
  - Featured published courses with category-based color themes
- **Django Admin (`/admin/`)**
  - Registered management for users, courses, sections, modules, content, enrollments, quizzes, questions, options, and attempts

## Project Structure

```text
EduFlex/
├── accounts/          # Custom Utilisateur model, auth views, and URLs
├── courses/           # Course models, home view, and root URLs
├── dashboard/         # Reserved for student & teacher dashboards
├── eduflex/           # Project settings, root URLs, WSGI/ASGI
├── quizzes/           # Quiz, Question, Option, and Tentative models
├── templates/         # base.html, home.html, accounts/login.html, accounts/register.html
└── manage.py
```

## Tech Stack

- **Backend:** Python, Django 6.1.2, SQLite
- **Media handling:** Pillow 13.0.0
- **Frontend:** Django Templates, Tailwind CSS (CDN), Google Fonts (*Fraunces*, *Plus Jakarta Sans*)

## Getting Started

1. **Clone the repository**
   ```bash
   git clone https://github.com/MessaiSaif/EduFlex.git
   cd EduFlex
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv .venv
   # Windows (PowerShell)
   .venv\Scripts\Activate.ps1
   # macOS / Linux
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install django pillow
   ```

4. **Apply database migrations**
   ```bash
   python manage.py migrate
   ```

5. **Create an admin account (optional)**
   ```bash
   python manage.py createsuperuser
   ```

6. **Run the development server**
   ```bash
   python manage.py runserver
   ```

Open `http://127.0.0.1:8000/` for the home page, or `http://127.0.0.1:8000/admin/` to manage users, courses, and quizzes.

## Main Routes

| Route | Description |
| :--- | :--- |
| `/` | Home page with live stats, progress, and published courses |
| `/accounts/connexion/` | Sign in |
| `/accounts/inscription/` | Create an account |
| `/accounts/deconnexion/` | Sign out |
| `/admin/` | Django administration panel |

## Roadmap

- Course catalog page with search and category filters
- Course detail & module viewer with progress toggling
- Interactive quiz-taking and immediate scoring flow
- Student and teacher dashboards (with frontend course creation and file uploads)
- Production configuration (`DEBUG = False`, environment-based `SECRET_KEY`, restricted `ALLOWED_HOSTS`)
