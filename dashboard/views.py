from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.models import Utilisateur
from courses.models import Contenu, Cours, Inscription, Module, Section
from quizzes.models import Option, Question, Quiz, Tentative

from .forms import ContenuForm, CoursForm, ModuleForm, QuestionForm, QuizForm, SectionForm


def _is_teacher_or_admin(user):
    return user.is_authenticated and (
        user.role in ("enseignant", "admin") or user.is_superuser
    )


def _get_owned_course_or_403(user, course_id):
    cours = get_object_or_404(Cours, id=course_id)
    if not (user.is_superuser or user.role == "admin" or cours.enseignant_id == user.id):
        raise PermissionDenied("Vous ne pouvez gérer que vos propres cours.")
    return cours


def _get_owned_quiz_or_403(user, quiz_id):
    quiz = get_object_or_404(Quiz.objects.select_related("cours"), id=quiz_id)
    if not (user.is_superuser or user.role == "admin" or quiz.cours.enseignant_id == user.id):
        raise PermissionDenied("Vous ne pouvez gérer que vos propres quiz.")
    return quiz


@login_required
def dashboard_view(request):
    if _is_teacher_or_admin(request.user):
        if request.user.is_superuser or request.user.role == "admin":
            cours_crees = (
                Cours.objects.all()
                .select_related("enseignant")
                .prefetch_related("inscriptions", "quizzes")
                .order_by("-date_creation", "-id")
            )
        else:
            cours_crees = (
                Cours.objects.filter(enseignant=request.user)
                .prefetch_related("inscriptions", "quizzes")
                .order_by("-date_creation", "-id")
            )

        total_inscrits = sum(c.inscriptions.count() for c in cours_crees)
        total_publies = sum(1 for c in cours_crees if c.est_publie)
        total_quiz = sum(c.quizzes.count() for c in cours_crees)
        return render(
            request,
            "dashboard/teacher.html",
            {
                "cours_crees": cours_crees,
                "total_inscrits": total_inscrits,
                "total_publies": total_publies,
                "total_quiz": total_quiz,
            },
        )

    inscriptions = (
        Inscription.objects.filter(etudiant=request.user)
        .select_related("cours", "cours__enseignant")
        .prefetch_related("modules_consultes")
    )
    tentatives = (
        Tentative.objects.filter(etudiant=request.user)
        .select_related("quiz", "quiz__cours")
        .order_by("-date_debut")
    )
    total_modules_valides = sum(i.nb_modules_consultes for i in inscriptions)
    scores = [t.score for t in tentatives]
    moyenne_quiz = round(sum(scores) / len(scores), 1) if scores else None

    return render(
        request,
        "dashboard/student.html",
        {
            "inscriptions": inscriptions,
            "tentatives": tentatives[:10],
            "total_modules_valides": total_modules_valides,
            "total_tentatives": tentatives.count(),
            "moyenne_quiz": moyenne_quiz,
        },
    )


@login_required
def teacher_course_create(request):
    if not _is_teacher_or_admin(request.user):
        raise PermissionDenied("Accès réservé aux enseignants.")

    if request.method == "POST":
        form = CoursForm(request.POST)
        if form.is_valid():
            cours = form.save(commit=False)
            if request.user.role == "enseignant":
                cours.enseignant = request.user
            else:
                teacher = Utilisateur.objects.filter(role="enseignant").first()
                if not teacher:
                    messages.error(
                        request,
                        "Créez d'abord un compte avec le rôle enseignant pour lui attribuer un cours.",
                    )
                    return render(request, "dashboard/course_form.html", {"form": form})
                cours.enseignant = teacher
            cours.save()
            messages.success(request, f"Cours « {cours.titre} » créé. Ajoutez maintenant ses sections et modules !")
            return redirect("teacher_course_edit", course_id=cours.id)
    else:
        form = CoursForm()

    return render(request, "dashboard/course_form.html", {"form": form})


@login_required
def teacher_course_edit(request, course_id):
    cours = _get_owned_course_or_403(request.user, course_id)

    if request.method == "POST":
        form = CoursForm(request.POST, instance=cours)
        if form.is_valid():
            form.save()
            messages.success(request, "Les informations du cours ont été enregistrées.")
            return redirect("teacher_course_edit", course_id=cours.id)
    else:
        form = CoursForm(instance=cours)

    sections = cours.sections.prefetch_related("modules__contenus").all()
    quizzes = cours.quizzes.prefetch_related("questions", "tentatives").all()
    inscriptions = (
        cours.inscriptions.select_related("etudiant")
        .prefetch_related("modules_consultes")
        .all()
    )

    return render(
        request,
        "dashboard/course_manage.html",
        {
            "cours": cours,
            "form": form,
            "sections": sections,
            "quizzes": quizzes,
            "inscriptions": inscriptions,
            "section_form": SectionForm(initial={"ordre": sections.count() + 1}),
            "module_form": ModuleForm(),
            "contenu_form": ContenuForm(),
            "quiz_form": QuizForm(),
        },
    )


@login_required
@require_POST
def teacher_course_delete(request, course_id):
    cours = _get_owned_course_or_403(request.user, course_id)
    titre = cours.titre
    cours.delete()
    messages.info(request, f"Cours « {titre} » supprimé.")
    return redirect("dashboard")


@login_required
@require_POST
def teacher_section_add(request, course_id):
    cours = _get_owned_course_or_403(request.user, course_id)
    form = SectionForm(request.POST)
    if form.is_valid():
        section = form.save(commit=False)
        section.cours = cours
        section.save()
        messages.success(request, f"Section « {section.titre} » ajoutée.")
    else:
        messages.error(request, "Veuillez saisir un titre de section valide.")
    return redirect("teacher_course_edit", course_id=cours.id)


@login_required
@require_POST
def teacher_section_delete(request, section_id):
    section = get_object_or_404(Section.objects.select_related("cours"), id=section_id)
    _get_owned_course_or_403(request.user, section.cours_id)
    course_id = section.cours_id
    section.delete()
    messages.info(request, "Section supprimée.")
    return redirect("teacher_course_edit", course_id=course_id)


@login_required
@require_POST
def teacher_module_add(request, section_id):
    section = get_object_or_404(Section.objects.select_related("cours"), id=section_id)
    _get_owned_course_or_403(request.user, section.cours_id)
    form = ModuleForm(request.POST)
    if form.is_valid():
        module = form.save(commit=False)
        module.section = section
        module.save()
        messages.success(request, f"Module « {module.titre} » ajouté.")
    else:
        messages.error(request, "Veuillez saisir un titre de module valide.")
    return redirect("teacher_course_edit", course_id=section.cours_id)


@login_required
@require_POST
def teacher_module_delete(request, module_id):
    module = get_object_or_404(Module.objects.select_related("section__cours"), id=module_id)
    _get_owned_course_or_403(request.user, module.section.cours_id)
    course_id = module.section.cours_id
    module.delete()
    messages.info(request, "Module supprimé.")
    return redirect("teacher_course_edit", course_id=course_id)


@login_required
@require_POST
def teacher_content_add(request, module_id):
    module = get_object_or_404(Module.objects.select_related("section__cours"), id=module_id)
    _get_owned_course_or_403(request.user, module.section.cours_id)
    form = ContenuForm(request.POST, request.FILES)
    if form.is_valid():
        contenu = form.save(commit=False)
        contenu.module = module
        if contenu.type_contenu == "texte" and not contenu.texte.strip():
            messages.error(request, "Veuillez saisir un texte pour une ressource de type Texte.")
        elif contenu.type_contenu == "pdf" and not contenu.fichier_pdf:
            messages.error(request, "Veuillez sélectionner un fichier PDF.")
        elif contenu.type_contenu == "video" and not contenu.url_video.strip():
            messages.error(request, "Veuillez saisir l'URL de la vidéo.")
        else:
            contenu.save()
            messages.success(request, "Ressource ajoutée au module.")
    else:
        messages.error(request, "Impossible d'ajouter cette ressource. Vérifiez les champs.")
    return redirect("teacher_course_edit", course_id=module.section.cours_id)


@login_required
@require_POST
def teacher_content_delete(request, content_id):
    contenu = get_object_or_404(Contenu.objects.select_related("module__section__cours"), id=content_id)
    _get_owned_course_or_403(request.user, contenu.module.section.cours_id)
    course_id = contenu.module.section.cours_id
    contenu.delete()
    messages.info(request, "Ressource supprimée.")
    return redirect("teacher_course_edit", course_id=course_id)


@login_required
@require_POST
def teacher_quiz_create(request, course_id):
    cours = _get_owned_course_or_403(request.user, course_id)
    form = QuizForm(request.POST)
    if form.is_valid():
        quiz = form.save(commit=False)
        quiz.cours = cours
        quiz.save()
        messages.success(request, f"Quiz « {quiz.titre} » créé. Ajoutez vos questions ci-dessous.")
        return redirect("teacher_quiz_manage", quiz_id=quiz.id)
    messages.error(request, "Veuillez vérifier les informations du quiz.")
    return redirect("teacher_course_edit", course_id=cours.id)


@login_required
def teacher_quiz_manage(request, quiz_id):
    quiz = _get_owned_quiz_or_403(request.user, quiz_id)

    if request.method == "POST":
        form = QuizForm(request.POST, instance=quiz)
        if form.is_valid():
            form.save()
            messages.success(request, "Paramètres du quiz mis à jour.")
            return redirect("teacher_quiz_manage", quiz_id=quiz.id)
    else:
        form = QuizForm(instance=quiz)

    questions = quiz.questions.prefetch_related("options").all()
    tentatives = quiz.tentatives.select_related("etudiant").order_by("-date_debut")[:20]

    return render(
        request,
        "dashboard/quiz_manage.html",
        {
            "quiz": quiz,
            "cours": quiz.cours,
            "form": form,
            "question_form": QuestionForm(),
            "questions": questions,
            "tentatives": tentatives,
        },
    )


@login_required
@require_POST
def teacher_quiz_delete(request, quiz_id):
    quiz = _get_owned_quiz_or_403(request.user, quiz_id)
    course_id = quiz.cours_id
    quiz.delete()
    messages.info(request, "Quiz supprimé.")
    return redirect("teacher_course_edit", course_id=course_id)


@login_required
@require_POST
def teacher_question_add(request, quiz_id):
    quiz = _get_owned_quiz_or_403(request.user, quiz_id)
    q_form = QuestionForm(request.POST)
    if not q_form.is_valid():
        messages.error(request, "Veuillez vérifier l'énoncé de la question.")
        return redirect("teacher_quiz_manage", quiz_id=quiz.id)

    raw_options = []
    for idx in range(1, 5):
        texte = request.POST.get(f"option_texte_{idx}", "").strip()
        if texte:
            est_correcte = request.POST.get(f"option_correcte_{idx}") == "on"
            raw_options.append((texte, est_correcte))

    if len(raw_options) < 2:
        messages.error(request, "Ajoutez au moins 2 options de réponse.")
        return redirect("teacher_quiz_manage", quiz_id=quiz.id)

    if not any(correct for _, correct in raw_options):
        messages.error(request, "Cochez au moins une bonne réponse.")
        return redirect("teacher_quiz_manage", quiz_id=quiz.id)

    question = q_form.save(commit=False)
    question.quiz = quiz
    question.save()

    for texte, est_correcte in raw_options:
        Option.objects.create(question=question, texte=texte, est_correcte=est_correcte)

    messages.success(request, "Question ajoutée au quiz.")
    return redirect("teacher_quiz_manage", quiz_id=quiz.id)


@login_required
@require_POST
def teacher_question_delete(request, question_id):
    question = get_object_or_404(Question.objects.select_related("quiz__cours"), id=question_id)
    _get_owned_quiz_or_403(request.user, question.quiz_id)
    quiz_id = question.quiz_id
    question.delete()
    messages.info(request, "Question supprimée.")
    return redirect("teacher_quiz_manage", quiz_id=quiz_id)
