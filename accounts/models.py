from django.contrib.auth.models import AbstractUser
from django.db import models


class Utilisateur(AbstractUser):
    ROLES = [
        ("etudiant", "Étudiant"),
        ("enseignant", "Enseignant"),
        ("admin", "Administrateur"),
    ]
    role = models.CharField(max_length=20, choices=ROLES, default="etudiant")
    photo = models.ImageField(upload_to="photos/", blank=True, null=True)
    bio = models.TextField(blank=True)
    etablissement = models.CharField(max_length=100, blank=True)

    @property
    def initial(self):
        if self.first_name:
            return self.first_name[0].upper()
        return self.username[0].upper() if self.username else "U"

    @property
    def display_name(self):
        full = f"{self.first_name} {self.last_name}".strip()
        return full if full else self.username