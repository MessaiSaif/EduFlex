# EduFlex

EduFlex is a Django-based learning platform for courses, quizzes, and student progress tracking, styled with Tailwind CSS and a clean, warm interface.

## Features

- **Accounts & Profiles (`accounts`)**
  - Custom `Utilisateur` model with roles (`etudiant`, `enseignant`, `admin`)
  - Registration, login (with safe `next` redirect handling), logout (POST), and profile editing with avatar upload
- **Courses & Progress Tracking (`courses`)**
  - Dynamic home page (`/`) with live stats, personalized resume cards, and featured courses
  - Course catalog (`/cours/`) with search, category filters, and enrollment progress indicators
  - Course reader (`/cours/<id>/`) with interactive section/module sidebar, text/PDF/video support (YouTube URL normalization), enrollment, module completion toggle, and previous/next navigation
- **Quizzes & Corrections (`quizzes`)**
  - Single-choice and multiple-choice questions with configurable points, time limit countdown timer, and max attempts
  - Post/Redirect/Get scoring flow saving `Tentative` records and selected options
  - Detailed results page with per-question corrections when enabled (`afficher_correction`)
- **Student & Teacher Dashboards (`dashboard`)**
  - **Student dashboard:** enrolled courses, progress bars, quiz count, average score, and recent attempt links
  - **Teacher dashboard:** full frontend course creation/editing/publishing, section & module management, text/PDF/video resource uploads, quiz & question builder, and enrolled student progress view
- **Django Admin (`/admin/`)**
  - Full administrative access to all models

## Project Structure

```text
EduFlex/
├── accounts/          # Custom Utilisateur model, auth views, profile form & URLs
├── courses/           # Course models, home/catalog/reader views & URLs
├── dashboard/         # Student & teacher dashboards, course & quiz management forms/views
├── eduflex/           # Project settings (env-ready), root URLs, WSGI/ASGI
├── quizzes/           # Quiz models, taking/scoring/results views & URLs
├── templates/         # base.html, home.html, accounts/, courses/, quizzes/, dashboard/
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

4. **Apply migrations**
   ```bash
   python manage.py migrate
   ```

5. **Load sample courses & quizzes (optional)**
   ```bash
   python manage.py seed_data
   ```

6. **Create an admin account (optional)**
   ```bash
   python manage.py createsuperuser
   ```

7. **Run the development server**
   ```bash
   python manage.py runserver
   ```

Open `http://127.0.0.1:8000/` in your browser.

## Environment Variables (Optional / Production)

| Variable | Default (local dev) | Purpose |
| :--- | :--- | :--- |
| `DJANGO_SECRET_KEY` | dev key | Production secret key |
| `DJANGO_DEBUG` | `True` | Set to `False` in production |
| `DJANGO_ALLOWED_HOSTS` | `*` | Comma-separated hostnames |

## Main Routes

| Route | Description |
| :--- | :--- |
| `/` | Home page with live stats, progress, and featured courses |
| `/cours/` | Published course catalog with search and category filters |
| `/cours/<id>/` | Course reader, syllabus sidebar, enrollment & quizzes |
| `/quizzes/<id>/` | Interactive quiz page (with optional countdown timer) |
| `/quizzes/tentatives/<id>/` | Quiz attempt result & detailed correction |
| `/dashboard/` | Student or teacher dashboard |
| `/dashboard/cours/nouveau/` | Create a new course (teachers/admins) |
| `/dashboard/cours/<id>/modifier/` | Manage course, sections, modules, resources, quizzes & students |
| `/dashboard/quiz/<id>/` | Manage quiz settings, questions, options & attempts |
| `/accounts/connexion/` | Sign in |
| `/accounts/inscription/` | Create an account |
| `/accounts/deconnexion/` | Sign out (POST) |
| `/accounts/profil/` | Edit profile |
| `/admin/` | Django administration panel |

## Running Tests

```bash
python manage.py test
```
