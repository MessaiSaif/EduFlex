from django.shortcuts import render
from .models import Cours, Inscription
from accounts.models import Utilisateur
from quizzes.models import Quiz


def home(request):
    """Page d'accueil principale EduFlex - design chaleureux et humanisé."""
    cours_publies = Cours.objects.filter(est_publie=True).select_related('enseignant')
    
    # Statistiques clés pour les 4 cartes du bandeau
    stats = {
        'cours_publies': cours_publies.count(),
        'enseignants': Utilisateur.objects.filter(role='enseignant').count(),
        'etudiants': Utilisateur.objects.filter(role='etudiant').count(),
        'quiz': Quiz.objects.count(),
    }
    
    # Inscriptions en cours de l'utilisateur connecté (Emna)
    inscriptions = []
    prochain_module_info = None
    modules_termines_semaine = 0

    if request.user.is_authenticated and request.user.role == 'etudiant':
        inscriptions = Inscription.objects.filter(
            etudiant=request.user
        ).select_related('cours', 'cours__enseignant').prefetch_related('modules_consultes')
        
        # Trouver le premier prochain module à suivre
        for insc in inscriptions:
            prochain = insc.prochain_module
            if prochain:
                restants = insc.total_modules - insc.nb_modules_consultes
                prochain_module_info = {
                    'module': prochain,
                    'cours': insc.cours,
                    'restants': restants,
                    'pourcentage': insc.progression_pourcentage,
                }
                break
        
        # Total des modules validés
        modules_termines_semaine = sum(i.nb_modules_consultes for i in inscriptions)

    # Cours du moment (les 3 cours créés par le professeur)
    cours_du_moment = cours_publies.order_by('-date_creation')[:3]

    context = {
        'stats': stats,
        'inscriptions': inscriptions,
        'prochain_module_info': prochain_module_info,
        'modules_termines_semaine': modules_termines_semaine,
        'cours_du_moment': cours_du_moment,
    }
    return render(request, 'home.html', context)
