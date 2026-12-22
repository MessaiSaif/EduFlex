from django.contrib import admin
from .models import Cours, Section, Module, Contenu, Inscription

for m in (Cours, Section, Module, Contenu, Inscription):
    admin.site.register(m)