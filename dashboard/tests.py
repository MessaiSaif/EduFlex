from django.test import TestCase
from django.urls import reverse

from accounts.models import Utilisateur
from courses.models import Contenu, Cours, Module, Section
from quizzes.models import Question, Quiz


class DashboardTests(TestCase):
    def setUp(self):
        self.teacher = Utilisateur.objects.create_user(
            username="prof_d", password="password123", role="enseignant"
        )
        self.other_teacher = Utilisateur.objects.create_user(
            username="prof_other", password="password123", role="enseignant"
        )
        self.student = Utilisateur.objects.create_user(
            username="stud_d", password="password123", role="etudiant"
        )

    def test_student_dashboard_and_teacher_access_denied(self):
        self.client.force_login(self.student)
        res = self.client.get(reverse("dashboard"))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "ESPACE ÉTUDIANT")

        res_create = self.client.get(reverse("teacher_course_create"))
        self.assertEqual(res_create.status_code, 403)

    def test_teacher_full_course_and_quiz_management(self):
        self.client.force_login(self.teacher)
        res = self.client.get(reverse("dashboard"))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "ESPACE ENSEIGNANT")

        # Create course
        res_course = self.client.post(
            reverse("teacher_course_create"),
            {
                "titre": "Python Basics",
                "categorie": "Informatique",
                "description": "Intro Python",
                "est_publie": "on",
            },
        )
        course = Cours.objects.get(titre="Python Basics")
        self.assertRedirects(res_course, reverse("teacher_course_edit", args=[course.id]))

        # Add section, module, and text content
        self.client.post(
            reverse("teacher_section_add", args=[course.id]),
            {"titre": "Start", "ordre": 1},
        )
        section = Section.objects.get(cours=course, titre="Start")
        self.client.post(
            reverse("teacher_module_add", args=[section.id]),
            {"titre": "Variables", "ordre": 1},
        )
        module = Module.objects.get(section=section, titre="Variables")
        self.client.post(
            reverse("teacher_content_add", args=[module.id]),
            {"type_contenu": "texte", "texte": "Hello Python"},
        )
        self.assertTrue(Contenu.objects.filter(module=module, type_contenu="texte").exists())

        # Create quiz and question with options
        res_quiz = self.client.post(
            reverse("teacher_quiz_create", args=[course.id]),
            {"titre": "Quiz 1", "duree_minutes": 10, "nb_tentatives_max": 2, "afficher_correction": "on"},
        )
        quiz = Quiz.objects.get(cours=course, titre="Quiz 1")
        self.assertRedirects(res_quiz, reverse("teacher_quiz_manage", args=[quiz.id]))

        self.client.post(
            reverse("teacher_question_add", args=[quiz.id]),
            {
                "enonce": "Type of 42?",
                "type_question": "unique",
                "points": 1,
                "option_texte_1": "int",
                "option_correcte_1": "on",
                "option_texte_2": "str",
            },
        )
        q = Question.objects.get(quiz=quiz)
        self.assertEqual(q.options.count(), 2)

        # Other teacher cannot edit this course
        self.client.force_login(self.other_teacher)
        res_forbidden = self.client.get(reverse("teacher_course_edit", args=[course.id]))
        self.assertEqual(res_forbidden.status_code, 403)
