from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from accounts.models import Utilisateur
from quizzes.models import Quiz

from .models import Cours, Inscription, Module


def home(request):
    """Page d'accueil principale EduFlex - 100% dynamique depuis la base."""
    cours_publies = Cours.objects.filter(est_publie=True).select_related("enseignant")

    stats = {
        "cours_publies": cours_publies.count(),
        "enseignants": Utilisateur.objects.filter(role="enseignant").count(),
        "etudiants": Utilisateur.objects.filter(role="etudiant").count(),
        "quiz": Quiz.objects.count(),
    }

    inscriptions = []
    prochain_module_info = None
    modules_termines_total = 0

    if request.user.is_authenticated and request.user.role == "etudiant":
        inscriptions = (
            Inscription.objects.filter(etudiant=request.user)
            .select_related("cours", "cours__enseignant")
            .prefetch_related("modules_consultes")
        )
        for insc in inscriptions:
            prochain = insc.prochain_module
            if prochain and prochain_module_info is None:
                prochain_module_info = {
                    "module": prochain,
                    "cours": insc.cours,
                    "restants": insc.total_modules - insc.nb_modules_consultes,
                    "pourcentage": insc.progression_pourcentage,
                }
        modules_termines_total = sum(i.nb_modules_consultes for i in inscriptions)

    cours_du_moment = cours_publies.order_by("-date_creation", "-id")[:3]
    quiz_du_jour = Quiz.objects.filter(cours__est_publie=True).select_related("cours").first()

    context = {
        "stats": stats,
        "inscriptions": inscriptions,
        "prochain_module_info": prochain_module_info,
        "modules_termines_semaine": modules_termines_total,
        "cours_du_moment": cours_du_moment,
        "quiz_du_jour": quiz_du_jour,
    }
    return render(request, "home.html", context)


def course_list(request):
    """Catalogue complet des cours publiés avec recherche et filtres par catégorie."""
    query = request.GET.get("q", "").strip()
    categorie_selected = request.GET.get("cat", "").strip()

    cours_qs = Cours.objects.filter(est_publie=True).select_related("enseignant").order_by("-date_creation", "-id")

    if query:
        cours_qs = cours_qs.filter(
            Q(titre__icontains=query)
            | Q(description__icontains=query)
            | Q(categorie__icontains=query)
            | Q(enseignant__first_name__icontains=query)
            | Q(enseignant__last_name__icontains=query)
            | Q(enseignant__username__icontains=query)
        )

    if categorie_selected:
        cours_qs = cours_qs.filter(categorie__iexact=categorie_selected)

    categories = sorted(
        {
            c
            for c in Cours.objects.filter(est_publie=True).values_list("categorie", flat=True)
            if c
        }
    )

    inscriptions_dict = {}
    if request.user.is_authenticated:
        for insc in Inscription.objects.filter(etudiant=request.user).select_related("cours").prefetch_related("modules_consultes"):
            inscriptions_dict[insc.cours_id] = insc.progression_pourcentage

    cours_cards = [
        {"cours": c, "progression": inscriptions_dict.get(c.id)}
        for c in cours_qs
    ]

    context = {
        "cours_cards": cours_cards,
        "categories": categories,
        "selected_cat": categorie_selected,
        "search_query": query,
    }
    return render(request, "courses/course_list.html", context)


def course_detail(request, course_id):
    """Espace d'apprentissage du cours avec sommaire interactif et lecteur de module."""
    cours = get_object_or_404(
        Cours.objects.select_related("enseignant").prefetch_related("sections__modules__contenus"),
        id=course_id,
    )

    can_preview_draft = request.user.is_authenticated and (
        request.user.is_superuser
        or request.user.role == "admin"
        or cours.enseignant_id == request.user.id
    )
    if not cours.est_publie and not can_preview_draft:
        raise Http404("Ce cours n'est pas encore publié.")

    inscription = None
    modules_consultes_ids = set()

    if request.user.is_authenticated:
        inscription = Inscription.objects.filter(etudiant=request.user, cours=cours).first()
        if inscription:
            modules_consultes_ids = set(inscription.modules_consultes.values_list("id", flat=True))

    all_modules = [
        mod
        for section in cours.sections.all()
        for mod in section.modules.all()
    ]

    selected_module_id = request.GET.get("module")
    active_module = None
    if selected_module_id:
        active_module = next((m for m in all_modules if str(m.id) == str(selected_module_id)), None)

    if not active_module and all_modules:
        non_consultes = [m for m in all_modules if m.id not in modules_consultes_ids]
        active_module = non_consultes[0] if non_consultes else all_modules[0]

    prev_module = None
    next_module = None
    if active_module and active_module in all_modules:
        idx = all_modules.index(active_module)
        if idx > 0:
            prev_module = all_modules[idx - 1]
        if idx < len(all_modules) - 1:
            next_module = all_modules[idx + 1]

    quizzes = cours.quizzes.prefetch_related("questions").all()

    context = {
        "cours": cours,
        "inscription": inscription,
        "modules_consultes_ids": modules_consultes_ids,
        "active_module": active_module,
        "prev_module": prev_module,
        "next_module": next_module,
        "quizzes": quizzes,
        "is_owner": can_preview_draft,
    }
    return render(request, "courses/course_detail.html", context)


@login_required
@require_POST
def enroll_course(request, course_id):
    """Inscrire l'étudiant connecté à un cours publié."""
    cours = get_object_or_404(Cours, id=course_id, est_publie=True)
    if request.user.role != "etudiant":
        messages.error(request, "Seuls les comptes étudiants peuvent s'inscrire aux cours.")
        return redirect("course_detail", course_id=cours.id)

    _, created = Inscription.objects.get_or_create(
        etudiant=request.user,
        cours=cours,
        defaults={"mode": "auto"},
    )
    if created:
        messages.success(
            request,
            f"Vous êtes inscrit au cours « {cours.titre} ». Bon apprentissage !",
        )
    else:
        messages.info(request, "Vous êtes déjà inscrit à ce cours.")

    return redirect("course_detail", course_id=cours.id)


@login_required
@require_POST
def toggle_module_complete(request, module_id):
    """Marquer ou démarquer un module comme terminé pour l'étudiant inscrit."""
    module = get_object_or_404(Module.objects.select_related("section__cours"), id=module_id)
    cours = module.section.cours

    inscription = Inscription.objects.filter(etudiant=request.user, cours=cours).first()
    if not inscription:
        messages.warning(
            request,
            "Inscrivez-vous d'abord à ce cours pour enregistrer votre progression.",
        )
        return redirect("course_detail", course_id=cours.id)

    detail_url = reverse("course_detail", args=[cours.id])
    if module in inscription.modules_consultes.all():
        inscription.modules_consultes.remove(module)
        messages.info(request, f"Module « {module.titre} » marqué comme à revoir.")
        return redirect(f"{detail_url}?module={module.id}")

    inscription.modules_consultes.add(module)
    messages.success(request, f"Module « {module.titre} » validé. Bravo pour votre avancée !")

    ordered_modules = list(
        Module.objects.filter(section__cours=cours).order_by("section__ordre", "ordre", "id")
    )
    target_id = module.id
    if module in ordered_modules:
        idx = ordered_modules.index(module)
        if idx < len(ordered_modules) - 1:
            target_id = ordered_modules[idx + 1].id

    return redirect(f"{detail_url}?module={target_id}")
