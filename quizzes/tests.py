from django.test import TestCase
from django.urls import reverse

from accounts.models import Utilisateur
from courses.models import Cours

from .models import Option, Question, Quiz, Tentative


class QuizzesTests(TestCase):
    def setUp(self):
        self.teacher = Utilisateur.objects.create_user(
            username="prof_q", password="password123", role="enseignant"
        )
        self.student = Utilisateur.objects.create_user(
            username="stud_q", password="password123", role="etudiant"
        )
        self.other = Utilisateur.objects.create_user(
            username="other_q", password="password123", role="etudiant"
        )
        self.course = Cours.objects.create(
            titre="Quiz Course", est_publie=True, enseignant=self.teacher
        )
        self.quiz = Quiz.objects.create(
            cours=self.course,
            titre="Module Quiz",
            duree_minutes=5,
            nb_tentatives_max=1,
            afficher_correction=True,
        )
        self.q1 = Question.objects.create(
            quiz=self.quiz, enonce="1+1?", type_question="unique", points=2
        )
        self.q1_ok = Option.objects.create(question=self.q1, texte="2", est_correcte=True)
        self.q1_no = Option.objects.create(question=self.q1, texte="3", est_correcte=False)

        self.q2 = Question.objects.create(
            quiz=self.quiz, enonce="Even?", type_question="multiple", points=2
        )
        self.q2_a = Option.objects.create(question=self.q2, texte="2", est_correcte=True)
        self.q2_b = Option.objects.create(question=self.q2, texte="4", est_correcte=True)
        self.q2_c = Option.objects.create(question=self.q2, texte="5", est_correcte=False)

    def test_quiz_submission_scoring_max_attempts_and_access(self):
        self.client.force_login(self.student)
        res = self.client.get(reverse("quiz_take", args=[self.quiz.id]))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "quiz-timer")

        res_submit = self.client.post(
            reverse("quiz_take", args=[self.quiz.id]),
            {
                f"question_{self.q1.id}": str(self.q1_ok.id),
                f"question_{self.q2.id}": [str(self.q2_a.id), str(self.q2_b.id)],
            },
        )
        tentative = Tentative.objects.get(etudiant=self.student, quiz=self.quiz)
        self.assertRedirects(res_submit, reverse("quiz_result", args=[tentative.id]))
        self.assertEqual(tentative.score, 100.0)
        self.assertTrue(tentative.reussi)

        res_result = self.client.get(reverse("quiz_result", args=[tentative.id]))
        self.assertContains(res_result, "Correction détaillée")

        # Max attempts reached redirects to latest result
        res_retry = self.client.get(reverse("quiz_take", args=[self.quiz.id]))
        self.assertRedirects(res_retry, reverse("quiz_result", args=[tentative.id]))

        # Another student cannot view this attempt
        self.client.force_login(self.other)
        res_other = self.client.get(reverse("quiz_result", args=[tentative.id]))
        self.assertEqual(res_other.status_code, 404)
