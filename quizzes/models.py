from django.conf import settings
from django.db import models
from courses.models import Cours


class Quiz(models.Model):
    cours = models.ForeignKey(Cours, on_delete=models.CASCADE, related_name="quizzes")
    titre = models.CharField(max_length=150)
    duree_minutes = models.PositiveIntegerField(null=True, blank=True)
    nb_tentatives_max = models.PositiveIntegerField(default=1)
    afficher_correction = models.BooleanField(default=False)

    class Meta:
        verbose_name_plural = "quizzes"

    def __str__(self):
        return self.titre

    @property
    def nb_questions(self):
        return self.questions.count()

    @property
    def total_points(self):
        return sum(q.points for q in self.questions.all())


class Question(models.Model):
    TYPES = [("unique", "Choix unique"), ("multiple", "Choix multiple")]
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="questions")
    enonce = models.TextField()
    type_question = models.CharField(max_length=10, choices=TYPES, default="unique")
    points = models.PositiveIntegerField(default=1)

    def __str__(self):
        return self.enonce[:50]


class Option(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="options")
    texte = models.CharField(max_length=200)
    est_correcte = models.BooleanField(default=False)

    def __str__(self):
        return self.texte


class Tentative(models.Model):
    etudiant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="tentatives")
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="tentatives")
    date_debut = models.DateTimeField(auto_now_add=True)
    date_fin = models.DateTimeField(null=True, blank=True)
    score = models.FloatField(default=0)
    reussi = models.BooleanField(default=False)
    options_choisies = models.ManyToManyField(Option, blank=True, related_name="tentatives")

    def __str__(self):
        return f"{self.etudiant} - {self.quiz}"