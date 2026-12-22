from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .models import Option, Quiz, Tentative

PASS_THRESHOLD = 60


@login_required
def quiz_take(request, quiz_id):
    """Passer un quiz avec chronomètre optionnel et correction immédiate."""
    quiz = get_object_or_404(
        Quiz.objects.select_related("cours", "cours__enseignant").prefetch_related("questions__options"),
        id=quiz_id,
    )

    is_staff_or_owner = (
        request.user.is_superuser
        or request.user.role == "admin"
        or quiz.cours.enseignant_id == request.user.id
    )
    if not quiz.cours.est_publie and not is_staff_or_owner:
        raise Http404("Ce quiz n'est pas encore disponible.")

    questions = list(quiz.questions.all())
    tentatives_precedentes = Tentative.objects.filter(
        etudiant=request.user,
        quiz=quiz,
    ).order_by("-date_debut")
    attempts_used = tentatives_precedentes.count()

    if not is_staff_or_owner and quiz.nb_tentatives_max and attempts_used >= quiz.nb_tentatives_max:
        derniere = tentatives_precedentes.first()
        messages.warning(
            request,
            f"Vous avez atteint le nombre maximum de tentatives ({quiz.nb_tentatives_max}) pour ce quiz.",
        )
        return redirect("quiz_result", tentative_id=derniere.id)

    if request.method == "POST":
        if not questions:
            messages.info(request, "Ce quiz ne contient pas encore de questions.")
            return redirect("course_detail", course_id=quiz.cours_id)

        score_obtenu = 0
        total_points = sum(q.points for q in questions)
        options_selectionnees = []

        for question in questions:
            if question.type_question == "unique":
                opt_id = request.POST.get(f"question_{question.id}", "").strip()
                if opt_id.isdigit():
                    option = Option.objects.filter(id=int(opt_id), question=question).first()
                    if option:
                        options_selectionnees.append(option)
                        if option.est_correcte:
                            score_obtenu += question.points
            else:
                opt_ids = [
                    int(x)
                    for x in request.POST.getlist(f"question_{question.id}")
                    if x.isdigit()
                ]
                if opt_ids:
                    bonnes_opts = set(
                        question.options.filter(est_correcte=True).values_list("id", flat=True)
                    )
                    choix_opts = set(opt_ids)
                    options_objs = list(Option.objects.filter(id__in=choix_opts, question=question))
                    options_selectionnees.extend(options_objs)
                    if choix_opts == {o.id for o in options_objs} and choix_opts == bonnes_opts:
                        score_obtenu += question.points

        pourcentage = round((score_obtenu / total_points) * 100, 1) if total_points > 0 else 100.0
        reussi = pourcentage >= PASS_THRESHOLD

        tentative = Tentative.objects.create(
            etudiant=request.user,
            quiz=quiz,
            date_fin=timezone.now(),
            score=pourcentage,
            reussi=reussi,
        )
        tentative.options_choisies.set(options_selectionnees)

        if reussi:
            messages.success(request, f"Bravo ! Quiz réussi avec {tentative.score} %.")
        else:
            messages.info(
                request,
                f"Votre score est de {tentative.score} %. Relisez le cours et réessayez si possible.",
            )

        return redirect("quiz_result", tentative_id=tentative.id)

    remaining = max(0, quiz.nb_tentatives_max - attempts_used) if quiz.nb_tentatives_max else None

    return render(
        request,
        "quizzes/quiz_take.html",
        {
            "quiz": quiz,
            "questions": questions,
            "attempts_used": attempts_used,
            "remaining_attempts": remaining,
        },
    )


@login_required
def quiz_result(request, tentative_id):
    """Résultat détaillé d'une tentative (avec correction si autorisée)."""
    tentative = get_object_or_404(
        Tentative.objects.select_related("etudiant", "quiz", "quiz__cours").prefetch_related(
            "options_choisies", "quiz__questions__options"
        ),
        id=tentative_id,
    )
    quiz = tentative.quiz

    is_staff_or_owner = (
        request.user.is_superuser
        or request.user.role == "admin"
        or quiz.cours.enseignant_id == request.user.id
    )
    if tentative.etudiant_id != request.user.id and not is_staff_or_owner:
        raise Http404("Résultat introuvable.")

    chosen_ids = set(tentative.options_choisies.values_list("id", flat=True))
    show_correction = quiz.afficher_correction or is_staff_or_owner

    question_results = []
    for question in quiz.questions.all():
        opts = list(question.options.all())
        correct_ids = {o.id for o in opts if o.est_correcte}
        selected_for_q = {o.id for o in opts if o.id in chosen_ids}
        is_correct = bool(correct_ids) and selected_for_q == correct_ids
        question_results.append(
            {
                "question": question,
                "options": [
                    {
                        "option": o,
                        "chosen": o.id in chosen_ids,
                    }
                    for o in opts
                ],
                "is_correct": is_correct,
            }
        )

    attempts_used = Tentative.objects.filter(etudiant=tentative.etudiant, quiz=quiz).count()
    can_retry = (
        tentative.etudiant_id == request.user.id
        and (not quiz.nb_tentatives_max or attempts_used < quiz.nb_tentatives_max)
    )
    remaining_attempts = (
        max(0, quiz.nb_tentatives_max - attempts_used) if quiz.nb_tentatives_max else None
    )

    return render(
        request,
        "quizzes/quiz_result.html",
        {
            "quiz": quiz,
            "tentative": tentative,
            "show_correction": show_correction,
            "question_results": question_results,
            "can_retry": can_retry,
            "remaining_attempts": remaining_attempts,
            "attempts_used": attempts_used,
            "pass_threshold": PASS_THRESHOLD,
        },
    )
