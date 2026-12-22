from django.test import TestCase
from django.urls import reverse

from .models import Utilisateur


class AccountsTests(TestCase):
    def test_register_login_profile_logout_flow(self):
        res = self.client.post(
            reverse("register"),
            {
                "username": "student_test",
                "email": "student@example.com",
                "first_name": "Lina",
                "last_name": "Ben",
                "password": "password123",
                "role": "etudiant",
            },
        )
        self.assertRedirects(res, reverse("home"))
        user = Utilisateur.objects.get(username="student_test")
        self.assertEqual(user.role, "etudiant")

        res_profile = self.client.post(
            reverse("profile"),
            {
                "first_name": "Lina",
                "last_name": "Updated",
                "email": "student@example.com",
                "etablissement": "FST",
                "bio": "Hello",
            },
        )
        self.assertRedirects(res_profile, reverse("profile"))
        user.refresh_from_db()
        self.assertEqual(user.last_name, "Updated")
        self.assertEqual(user.etablissement, "FST")

        res_logout = self.client.post(reverse("logout"))
        self.assertRedirects(res_logout, reverse("home"))

        res_login = self.client.post(
            reverse("login"),
            {"username": "student_test", "password": "password123", "next": "https://evil.example/"},
        )
        self.assertRedirects(res_login, reverse("home"))

    def test_register_rejects_short_password(self):
        res = self.client.post(
            reverse("register"),
            {"username": "shortpw", "password": "123", "role": "etudiant"},
        )
        self.assertEqual(res.status_code, 200)
        self.assertFalse(Utilisateur.objects.filter(username="shortpw").exists())
