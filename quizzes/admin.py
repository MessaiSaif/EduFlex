from django.contrib import admin
from .models import Quiz, Question, Option, Tentative

for m in (Quiz, Question, Option, Tentative):
    admin.site.register(m)