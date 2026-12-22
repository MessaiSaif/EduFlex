from django.test import TestCase
from django.urls import reverse

from accounts.models import Utilisateur

from .models import Contenu, Cours, Inscription, Module, Section


class CoursesTests(TestCase):
    def setUp(self):
        self.teacher = Utilisateur.objects.create_user(
            username="prof", password="password123", role="enseignant", first_name="Prof"
        )
        self.student = Utilisateur.objects.create_user(
            username="stud", password="password123", role="etudiant", first_name="Stud"
        )
        self.course = Cours.objects.create(
            titre="Django Web",
            description="Learn Django step by step",
            categorie="Informatique",
            est_publie=True,
            enseignant=self.teacher,
        )
        self.draft = Cours.objects.create(
            titre="Draft Course",
            categorie="Mathématiques",
            est_publie=False,
            enseignant=self.teacher,
        )
        s1 = Section.objects.create(cours=self.course, titre="Intro", ordre=1)
        s2 = Section.objects.create(cours=self.course, titre="Models", ordre=2)
        self.m1 = Module.objects.create(section=s1, titre="Install", ordre=1)
        self.m2 = Module.objects.create(section=s2, titre="Relations", ordre=1)
        self.contenu = Contenu.objects.create(
            module=self.m1,
            type_contenu="video",
            url_video="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        )

    def test_youtube_embed_url(self):
        self.assertEqual(
            self.contenu.youtube_embed_url, "https://www.youtube.com/embed/dQw4w9WgXcQ"
        )
        self.contenu.url_video = "https://youtu.be/abc123_XY"
        self.assertEqual(self.contenu.youtube_embed_url, "https://www.youtube.com/embed/abc123_XY")
        self.contenu.url_video = "https://example.com/video"
        self.assertIsNone(self.contenu.youtube_embed_url)

    def test_catalog_search_filter_and_draft_hidden(self):
        res = self.client.get(reverse("course_list"))
        self.assertContains(res, "Django Web")
        self.assertNotContains(res, "Draft Course")

        res_filter = self.client.get(reverse("course_list"), {"cat": "Informatique", "q": "Django"})
        self.assertContains(res_filter, "Django Web")

        res_empty = self.client.get(reverse("course_list"), {"cat": "Mathématiques"})
        self.assertNotContains(res_empty, "Django Web")

        res_draft = self.client.get(reverse("course_detail", args=[self.draft.id]))
        self.assertEqual(res_draft.status_code, 404)

    def test_enroll_and_toggle_module_across_sections(self):
        self.client.force_login(self.student)
        res = self.client.post(reverse("enroll_course", args=[self.course.id]))
        self.assertRedirects(res, reverse("course_detail", args=[self.course.id]))
        insc = Inscription.objects.get(etudiant=self.student, cours=self.course)
        self.assertEqual(insc.progression_pourcentage, 0)

        res_toggle = self.client.post(reverse("toggle_module_complete", args=[self.m1.id]))
        expected = f"{reverse('course_detail', args=[self.course.id])}?module={self.m2.id}"
        self.assertRedirects(res_toggle, expected)
        insc.refresh_from_db()
        self.assertEqual(insc.progression_pourcentage, 50)

    def test_teacher_cannot_enroll_but_can_preview_draft(self):
        self.client.force_login(self.teacher)
        res_draft = self.client.get(reverse("course_detail", args=[self.draft.id]))
        self.assertEqual(res_draft.status_code, 200)

        self.client.post(reverse("enroll_course", args=[self.course.id]))
        self.assertFalse(Inscription.objects.filter(etudiant=self.teacher, cours=self.course).exists())
