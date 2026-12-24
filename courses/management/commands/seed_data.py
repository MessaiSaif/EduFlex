from django.core.management.base import BaseCommand

from accounts.models import Utilisateur
from courses.models import Contenu, Cours, Inscription, Module, Section
from quizzes.models import Option, Question, Quiz


DJANGO_MODULES_CONTENT = {
    "Installation et premier projet Django": (
        "Django est un framework web Python complet qui suit le principe « batteries included ».\n\n"
        "1. Créer et activer un environnement virtuel (.venv) pour isoler les dépendances du projet.\n"
        "2. Installer Django avec pip install django.\n"
        "3. Initialiser le projet avec django-admin startproject eduflex .\n"
        "4. Lancer le serveur local grâce à python manage.py runserver et ouvrir http://127.0.0.1:8000/."
    ),
    "Comprendre l'architecture MVT": (
        "Django repose sur l'architecture MVT (Model – View – Template) :\n\n"
        "- Model (Modèle) : définit la structure des données et dialogue avec la base de données via l'ORM.\n"
        "- View (Vue) : reçoit la requête HTTP, applique la logique métier et renvoie une réponse.\n"
        "- Template : génère le HTML dynamique présenté à l'utilisateur grâce au Django Template Language (DTL).\n"
        "- URLconf (urls.py) : associe chaque adresse URL à la vue correspondante."
    ),
    "Créer ses premiers modèles et migrer": (
        "Un modèle Django est une classe Python héritant de django.db.models.Model.\n\n"
        "Chaque attribut de la classe devient une colonne dans la table SQLite. "
        "Après chaque modification de models.py, deux commandes sont essentielles :\n"
        "1. python manage.py makemigrations : génère le fichier de migration décrivant les changements.\n"
        "2. python manage.py migrate : applique réellement les tables et colonnes en base de données."
    ),
    "Les relations entre modèles": (
        "Les bases relationnelles relient les entités entre elles grâce à trois types de champs Django :\n\n"
        "- ForeignKey (1-N) : un enseignant peut publier plusieurs cours, un cours appartient à un seul enseignant.\n"
        "- ManyToManyField (N-N) : un étudiant peut consulter plusieurs modules et un module peut être consulté par plusieurs étudiants.\n"
        "- OneToOneField (1-1) : associe exactement un objet à un autre (ex. profil étendu)."
    ),
    "Vues fonctionnelles et contexte": (
        "Une vue fonctionnelle prend un objet HttpRequest en paramètre et retourne une HttpResponse.\n\n"
        "En pratique, on utilise le raccourci render(request, 'template.html', context). "
        "Le dictionnaire context transporte les données issues de l'ORM vers le template HTML. "
        "Les décorateurs comme @login_required et @require_POST sécurisent l'accès aux vues."
    ),
    "Templates et affichage dynamique": (
        "Le moteur de templates Django évite la duplication grâce à l'héritage :\n\n"
        "- {% extends 'base.html' %} réutilise la barre de navigation et le pied de page.\n"
        "- {% block content %} ... {% endblock %} définit la zone propre à chaque page.\n"
        "- {{ variable }} affiche une valeur et {% for item in liste %} parcourt une collection."
    ),
    "Formulaires et validation des données": (
        "Les ModelForm de Django génèrent automatiquement les champs HTML à partir d'un modèle "
        "et valident les saisies côté serveur.\n\n"
        "Tout formulaire POST doit inclure {% csrf_token %} pour se protéger contre les attaques CSRF. "
        "Après validation (form.is_valid()), on redirige l'utilisateur (pattern Post/Redirect/Get)."
    ),
    "Administration Django personnalisée": (
        "Django fournit une interface d'administration prête à l'emploi accessible sur /admin/.\n\n"
        "En enregistrant vos modèles dans admin.py avec @admin.register(...) et UserAdmin, "
        "vous obtenez immédiatement des écrans de recherche, filtrage et édition pour gérer toute la plateforme."
    ),
}

DJANGO_MODELS_QUIZ = [
    (
        "Quelle classe doit hériter un modèle Django standard ?",
        "unique",
        [
            ("django.db.models.Model", True),
            ("django.views.View", False),
            ("django.forms.Form", False),
            ("django.db.Schema", False),
        ],
    ),
    (
        "Quel champ Django représente une relation un-à-plusieurs (1-N) ?",
        "unique",
        [
            ("ForeignKey", True),
            ("ManyToManyField", False),
            ("OneToOneField", False),
            ("CharField", False),
        ],
    ),
    (
        "Quelle commande génère les fichiers de migration après une modification des modèles ?",
        "unique",
        [
            ("python manage.py makemigrations", True),
            ("python manage.py migrate", False),
            ("python manage.py runserver", False),
            ("python manage.py collectstatic", False),
        ],
    ),
    (
        "Quelle commande applique les migrations à la base de données ?",
        "unique",
        [
            ("python manage.py migrate", True),
            ("python manage.py makemigrations", False),
            ("python manage.py check", False),
            ("python manage.py shell", False),
        ],
    ),
    (
        "Quels champs permettent de stocker une date ou une heure en Django ?",
        "multiple",
        [
            ("DateField", True),
            ("DateTimeField", True),
            ("BooleanField", False),
            ("IntegerField", False),
        ],
    ),
    (
        "Quel paramètre de ForeignKey définit le comportement lors de la suppression de l'objet parent ?",
        "unique",
        [
            ("on_delete", True),
            ("related_name", False),
            ("default", False),
            ("null", False),
        ],
    ),
    (
        "Quelle option permet de laisser un champ vide dans un formulaire Django ?",
        "unique",
        [
            ("blank=True", True),
            ("unique=True", False),
            ("editable=False", False),
            ("primary_key=True", False),
        ],
    ),
    (
        "Quelle méthode retourne une représentation lisible d'une instance de modèle ?",
        "unique",
        [
            ("__str__(self)", True),
            ("__init__(self)", False),
            ("__len__(self)", False),
            ("get_label(self)", False),
        ],
    ),
    (
        "Quelles méthodes de QuerySet retournent une collection d'objets ?",
        "multiple",
        [
            ("filter()", True),
            ("all()", True),
            ("get()", False),
            ("count()", False),
        ],
    ),
    (
        "Dans quelle classe interne d'un modèle configure-t-on le tri par défaut (ordering) ou verbose_name_plural ?",
        "unique",
        [
            ("class Meta", True),
            ("class Config", False),
            ("class Admin", False),
            ("class Settings", False),
        ],
    ),
]

DJANGO_VIEWS_QUIZ = [
    (
        "Quelle fonction Django est couramment utilisée pour afficher un template avec un contexte ?",
        "unique",
        [
            ("render()", True),
            ("redirect()", False),
            ("reverse()", False),
            ("include()", False),
        ],
    ),
    (
        "Quel fichier définit les routes principales d'un projet Django ?",
        "unique",
        [
            ("urls.py", True),
            ("views.py", False),
            ("models.py", False),
            ("admin.py", False),
        ],
    ),
    (
        "Quelle balise de template permet d'hériter d'un template parent comme base.html ?",
        "unique",
        [
            ("{% extends 'base.html' %}", True),
            ("{% include 'base.html' %}", False),
            ("{% import 'base.html' %}", False),
            ("{% block 'base.html' %}", False),
        ],
    ),
    (
        "Quelle balise protège les formulaires POST contre les attaques CSRF ?",
        "unique",
        [
            ("{% csrf_token %}", True),
            ("{% safe_post %}", False),
            ("{% auth_token %}", False),
            ("{% form_guard %}", False),
        ],
    ),
    (
        "Quel décorateur force la connexion d'un utilisateur avant d'accéder à une vue ?",
        "unique",
        [
            ("@login_required", True),
            ("@require_POST", False),
            ("@csrf_exempt", False),
            ("@staff_only", False),
        ],
    ),
    (
        "Quelles fonctions servent à gérer les redirections et les erreurs 404 ?",
        "multiple",
        [
            ("redirect()", True),
            ("get_object_or_404()", True),
            ("makemigrations()", False),
            ("authenticate()", False),
        ],
    ),
    (
        "Comment affiche-t-on la valeur d'une variable Django dans un template HTML ?",
        "unique",
        [
            ("{{ variable }}", True),
            ("{% variable %}", False),
            ("{# variable #}", False),
            ("$(variable)", False),
        ],
    ),
    (
        "Quelle balise génère dynamiquement une URL à partir de son nom dans urls.py ?",
        "unique",
        [
            ("{% url 'nom' %}", True),
            ("{% link 'nom' %}", False),
            ("{% route 'nom' %}", False),
            ("{% path 'nom' %}", False),
        ],
    ),
    (
        "Quelles méthodes HTTP sont couramment gérées dans une vue Django ?",
        "multiple",
        [
            ("GET", True),
            ("POST", True),
            ("SQL", False),
            ("HTML", False),
        ],
    ),
    (
        "Quelle fonction permet d'inclure les routes d'une application dans eduflex/urls.py ?",
        "unique",
        [
            ("include()", True),
            ("extend()", False),
            ("render()", False),
            ("static()", False),
        ],
    ),
]

ML_QUIZ_QUESTIONS = [
    (
        "Qu'est-ce que l'apprentissage supervisé en Machine Learning ?",
        "unique",
        [
            ("Un apprentissage à partir de données étiquetées (entrées + sorties connues)", True),
            ("Un apprentissage sans aucune donnée", False),
            ("Un algorithme de tri alphabétique", False),
            ("Une base de données relationnelle", False),
        ],
    ),
    (
        "Quel type de problème consiste à prédire une catégorie (ex. spam / non-spam) ?",
        "unique",
        [
            ("Classification", True),
            ("Régression", False),
            ("Clustering", False),
            ("Compression", False),
        ],
    ),
    (
        "Quel algorithme est principalement utilisé pour prédire une valeur numérique continue ?",
        "unique",
        [
            ("Régression linéaire", True),
            ("K-Means", False),
            ("Naive Bayes", False),
            ("ACP (PCA)", False),
        ],
    ),
    (
        "Quelles tâches relèvent de l'apprentissage non supervisé ?",
        "multiple",
        [
            ("Clustering (K-Means)", True),
            ("Réduction de dimension (PCA)", True),
            ("Régression linéaire", False),
            ("Classification d'images étiquetées", False),
        ],
    ),
    (
        "Qu'appelle-t-on le surapprentissage (overfitting) ?",
        "unique",
        [
            ("Le modèle mémorise les données d'entraînement et généralise mal", True),
            ("Le modèle est trop simple pour apprendre", False),
            ("Le dataset contient trop peu de colonnes", False),
            ("Le serveur n'a plus de mémoire vive", False),
        ],
    ),
    (
        "Pourquoi sépare-t-on les données en jeu d'entraînement et jeu de test (train/test split) ?",
        "unique",
        [
            ("Pour évaluer la capacité de généralisation sur des données jamais vues", True),
            ("Pour supprimer la moitié du fichier CSV", False),
            ("Pour accélérer la sauvegarde SQL", False),
            ("Pour remplacer la normalisation", False),
        ],
    ),
    (
        "Quelles métriques servent à évaluer un modèle de classification ?",
        "multiple",
        [
            ("Accuracy (exactitude)", True),
            ("F1-score", True),
            ("Erreur quadratique moyenne (MSE)", False),
            ("R²", False),
        ],
    ),
    (
        "À quoi sert une matrice de confusion ?",
        "unique",
        [
            ("Comparer les classes prédites aux classes réelles (VP, VN, FP, FN)", True),
            ("Visualiser les valeurs manquantes d'un tableau", False),
            ("Encoder des textes en UTF-8", False),
            ("Choisir le taux d'apprentissage automatiquement", False),
        ],
    ),
    (
        "Quelle bibliothèque Python est la plus utilisée pour les algorithmes classiques de ML ?",
        "unique",
        [
            ("scikit-learn", True),
            ("Django", False),
            ("Pillow", False),
            ("Flask", False),
        ],
    ),
    (
        "À quoi sert la validation croisée (cross-validation) ?",
        "unique",
        [
            ("Obtenir une estimation plus fiable de la performance sur plusieurs découpages", True),
            ("Traduire les étiquettes en anglais", False),
            ("Supprimer les doublons dans Git", False),
            ("Générer automatiquement des graphiques HTML", False),
        ],
    ),
]


def _seed_quiz(cours, titre, questions, duree_minutes=15, nb_tentatives_max=3):
    quiz, _ = Quiz.objects.get_or_create(
        cours=cours,
        titre=titre,
        defaults={
            "duree_minutes": duree_minutes,
            "nb_tentatives_max": nb_tentatives_max,
            "afficher_correction": True,
        },
    )
    quiz.duree_minutes = duree_minutes
    quiz.nb_tentatives_max = nb_tentatives_max
    quiz.afficher_correction = True
    quiz.save()

    if quiz.questions.count() == 0:
        for enonce, qtype, options in questions:
            q = Question.objects.create(quiz=quiz, enonce=enonce, type_question=qtype, points=2)
            for texte, ok in options:
                Option.objects.create(question=q, texte=texte, est_correcte=ok)
    return quiz


def _ensure_module_text(module, texte):
    if not module.contenus.exists():
        Contenu.objects.create(module=module, type_contenu="texte", texte=texte)


class Command(BaseCommand):
    help = "Populate EduFlex with sample courses, module contents, and quizzes (idempotent)."

    def handle(self, *args, **options):
        # 1. Teachers
        wissem, w_created = Utilisateur.objects.get_or_create(
            username="wissem_el_jaouad",
            defaults={
                "first_name": "Wissem",
                "last_name": "El Jaouad",
                "email": "wissemjaouad@gmail.com",
                "role": "enseignant",
            },
        )
        if w_created:
            wissem.set_password("wissem123")
            wissem.save()

        ahlem, a_created = Utilisateur.objects.get_or_create(
            username="ahlem_arfaoui",
            defaults={
                "first_name": "Ahlem",
                "last_name": "Arfaoui",
                "email": "ahlem.arfaoui@eduflex.tn",
                "role": "enseignant",
                "bio": "Enseignante en Machine Learning, Data Science et Statistiques.",
            },
        )
        if a_created:
            ahlem.set_password("ahlem123")
            ahlem.save()
        elif ahlem.role != "enseignant":
            ahlem.role = "enseignant"
            ahlem.first_name = ahlem.first_name or "Ahlem"
            ahlem.last_name = ahlem.last_name or "Arfaoui"
            ahlem.save()

        # 2. Course 1: Django (Wissem El Jaouad)
        c_django, _ = Cours.objects.get_or_create(
            titre="Django de zéro à la mise en ligne",
            defaults={
                "enseignant": wissem,
                "categorie": "Informatique",
                "description": (
                    "Apprenez à construire une application web complète avec Django : "
                    "modèles, vues, templates, formulaires et administration."
                ),
                "est_publie": True,
            },
        )
        django_structure = [
            (1, "Prise en main", [
                (1, "Installation et premier projet Django"),
                (2, "Comprendre l'architecture MVT"),
            ]),
            (2, "Modèles et Base de données", [
                (1, "Créer ses premiers modèles et migrer"),
                (2, "Les relations entre modèles"),
            ]),
            (3, "Vues et Templates", [
                (1, "Vues fonctionnelles et contexte"),
                (2, "Templates et affichage dynamique"),
            ]),
            (4, "Formulaires et Administration", [
                (1, "Formulaires et validation des données"),
                (2, "Administration Django personnalisée"),
            ]),
        ]
        for s_ordre, s_titre, modules in django_structure:
            sec, _ = Section.objects.get_or_create(
                cours=c_django, titre=s_titre, defaults={"ordre": s_ordre}
            )
            for m_ordre, m_titre in modules:
                mod, _ = Module.objects.get_or_create(
                    section=sec, titre=m_titre, defaults={"ordre": m_ordre}
                )
                if m_titre in DJANGO_MODULES_CONTENT:
                    _ensure_module_text(mod, DJANGO_MODULES_CONTENT[m_titre])

        _seed_quiz(c_django, "Quiz Django : Les Modèles", DJANGO_MODELS_QUIZ)
        _seed_quiz(c_django, "Quiz Django : Vues, URLs et Templates", DJANGO_VIEWS_QUIZ)

        # 3. Course 2: Introduction au Machine Learning (Ahlem Arfaoui)
        c_ml, _ = Cours.objects.get_or_create(
            titre="Introduction au Machine Learning",
            defaults={
                "enseignant": ahlem,
                "categorie": "Machine Learning",
                "description": (
                    "Découvrez les bases de l'apprentissage automatique : apprentissage supervisé "
                    "et non supervisé, classification, régression et évaluation de modèles."
                ),
                "est_publie": True,
            },
        )
        c_ml.enseignant = ahlem
        c_ml.categorie = "Machine Learning"
        c_ml.est_publie = True
        c_ml.save()

        ml_structure = [
            (1, "Fondations du Machine Learning", [
                (
                    1,
                    "Qu'est-ce que l'apprentissage automatique ?",
                    "Le Machine Learning permet à un programme d'apprendre des motifs à partir de données "
                    "plutôt que de suivre uniquement des règles codées à la main.\n\n"
                    "On distingue trois grandes familles : l'apprentissage supervisé, non supervisé et par renforcement.",
                ),
                (
                    2,
                    "Apprentissage supervisé vs non supervisé",
                    "- Supervisé : chaque exemple possède une étiquette connue (ex. prix d'une maison, email spam).\n"
                    "- Non supervisé : aucune étiquette n'est fournie ; l'algorithme regroupe ou résume les données (ex. K-Means, PCA).",
                ),
            ]),
            (2, "Modèles classiques", [
                (
                    1,
                    "Régression linéaire et logistique",
                    "La régression linéaire prédit une grandeur continue (température, salaire). "
                    "Malgré son nom, la régression logistique est utilisée pour la classification binaire en estimant une probabilité entre 0 et 1.",
                ),
                (
                    2,
                    "Arbres de décision",
                    "Un arbre de décision découpe les données en règles successives faciles à interpréter. "
                    "Attention au surapprentissage si la profondeur de l'arbre n'est pas maîtrisée.",
                ),
            ]),
            (3, "Évaluation et bonnes pratiques", [
                (
                    1,
                    "Train/test split et validation croisée",
                    "Pour mesurer objectivement la généralisation, on sépare les données en entraînement et test "
                    "(souvent 80 % / 20 %). La validation croisée k-fold renforce la fiabilité de la mesure.",
                ),
                (
                    2,
                    "Métriques et matrice de confusion",
                    "En classification, la matrice de confusion détaille vrais positifs, vrais négatifs, faux positifs et faux négatifs. "
                    "On en déduit l'accuracy, la précision, le rappel et le F1-score.",
                ),
            ]),
        ]
        ml_first_mod = None
        for s_ordre, s_titre, modules in ml_structure:
            sec, _ = Section.objects.get_or_create(
                cours=c_ml, titre=s_titre, defaults={"ordre": s_ordre}
            )
            for m_ordre, m_titre, m_texte in modules:
                mod, _ = Module.objects.get_or_create(
                    section=sec, titre=m_titre, defaults={"ordre": m_ordre}
                )
                _ensure_module_text(mod, m_texte)
                if ml_first_mod is None:
                    ml_first_mod = mod

        _seed_quiz(c_ml, "Quiz Machine Learning : Fondamentaux", ML_QUIZ_QUESTIONS)

        # 4. Course 3: Statistiques pour débutants (Ahlem Arfaoui)
        c_stat, _ = Cours.objects.get_or_create(
            titre="Statistiques pour débutants",
            defaults={
                "enseignant": ahlem,
                "categorie": "Mathématiques",
                "description": (
                    "Moyennes, médianes, variance et probabilités : l'essentiel pour analyser "
                    "et interpréter des données avec clarté."
                ),
                "est_publie": True,
            },
        )
        c_stat.enseignant = ahlem
        c_stat.categorie = "Mathématiques"
        c_stat.est_publie = True
        c_stat.save()

        stat_structure = [
            (1, "Statistiques descriptives", [
                (
                    1,
                    "Variables qualitatives et quantitatives",
                    "Une variable qualitative décrit une catégorie (couleur, filière). "
                    "Une variable quantitative mesure une quantité numérique, discrète ou continue.",
                ),
                (
                    2,
                    "Moyenne, médiane et mode",
                    "La moyenne est sensible aux valeurs extrêmes ; la médiane sépare la série en deux parts égales "
                    "et offre une mesure de tendance centrale plus robuste.",
                ),
                (
                    3,
                    "Variance et écart-type",
                    "Ces indicateurs mesurent la dispersion des données autour de la moyenne. "
                    "Plus l'écart-type est faible, plus les valeurs sont regroupées.",
                ),
            ]),
            (2, "Visualisation et probabilités", [
                (
                    1,
                    "Lire un histogramme et une boîte à moustaches",
                    "L'histogramme montre la forme d'une distribution ; la boîte à moustaches (boxplot) "
                    "met en évidence la médiane, les quartiles et les valeurs aberrantes.",
                ),
                (
                    2,
                    "Introduction aux probabilités",
                    "Une probabilité est toujours comprise entre 0 et 1. "
                    "Pour deux événements indépendants A et B, P(A ∩ B) = P(A) × P(B).",
                ),
            ]),
        ]
        for s_ordre, s_titre, modules in stat_structure:
            sec, _ = Section.objects.get_or_create(
                cours=c_stat, titre=s_titre, defaults={"ordre": s_ordre}
            )
            for m_ordre, m_titre, m_texte in modules:
                mod, _ = Module.objects.get_or_create(
                    section=sec, titre=m_titre, defaults={"ordre": m_ordre}
                )
                _ensure_module_text(mod, m_texte)

        # 5. Enroll Emna in ML if she exists and isn't already enrolled
        emna = Utilisateur.objects.filter(username="emna").first()
        if emna and ml_first_mod:
            insc_ml, created = Inscription.objects.get_or_create(etudiant=emna, cours=c_ml)
            if created:
                insc_ml.modules_consultes.add(ml_first_mod)

        self.stdout.write(self.style.SUCCESS("EduFlex seed data applied successfully."))
        for c in Cours.objects.select_related("enseignant").order_by("id"):
            self.stdout.write(
                f"  - Course {c.id}: {c.titre} ({c.categorie}) | prof={c.enseignant.display_name} "
                f"| modules={c.total_modules} | quizzes={c.quizzes.count()}"
            )
