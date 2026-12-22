from django import forms

from courses.models import Contenu, Cours, Module, Section
from quizzes.models import Question, Quiz


INPUT_CLASS = (
    "w-full px-4 py-2.5 bg-[#FAF8F5] border border-[#ECE7DF] rounded-xl text-sm "
    "text-stone-800 placeholder-stone-400 focus:outline-none focus:ring-2 "
    "focus:ring-brand-500/20 focus:border-brand-500 transition"
)
FILE_CLASS = (
    "block w-full text-xs text-stone-600 file:mr-3 file:py-2 file:px-4 "
    "file:rounded-full file:border-0 file:text-xs file:font-semibold "
    "file:bg-brand-50 file:text-brand-700 hover:file:bg-brand-100"
)
CHECKBOX_CLASS = "w-4 h-4 text-brand-700 border-stone-300 rounded focus:ring-brand-500"


class CoursForm(forms.ModelForm):
    class Meta:
        model = Cours
        fields = ["titre", "categorie", "description", "est_publie"]
        labels = {
            "titre": "Titre du cours",
            "categorie": "Catégorie",
            "description": "Description",
            "est_publie": "Publier ce cours (visible par les étudiants)",
        }
        widgets = {
            "titre": forms.TextInput(attrs={"class": INPUT_CLASS, "placeholder": "Titre du cours"}),
            "categorie": forms.TextInput(attrs={"class": INPUT_CLASS, "placeholder": "Informatique, Mathématiques..."}),
            "description": forms.Textarea(attrs={"class": INPUT_CLASS, "rows": 4, "placeholder": "Présentez les objectifs du cours..."}),
            "est_publie": forms.CheckboxInput(attrs={"class": CHECKBOX_CLASS}),
        }


class SectionForm(forms.ModelForm):
    class Meta:
        model = Section
        fields = ["titre", "ordre"]
        labels = {"titre": "Titre de la section", "ordre": "Ordre"}
        widgets = {
            "titre": forms.TextInput(attrs={"class": INPUT_CLASS, "placeholder": "Nom de la section"}),
            "ordre": forms.NumberInput(attrs={"class": INPUT_CLASS, "min": 1}),
        }


class ModuleForm(forms.ModelForm):
    class Meta:
        model = Module
        fields = ["titre", "ordre"]
        labels = {"titre": "Titre du module", "ordre": "Ordre"}
        widgets = {
            "titre": forms.TextInput(attrs={"class": INPUT_CLASS, "placeholder": "Nom du module"}),
            "ordre": forms.NumberInput(attrs={"class": INPUT_CLASS, "min": 1}),
        }


class ContenuForm(forms.ModelForm):
    class Meta:
        model = Contenu
        fields = ["type_contenu", "texte", "fichier_pdf", "url_video"]
        labels = {
            "type_contenu": "Type de ressource",
            "texte": "Contenu texte",
            "fichier_pdf": "Fichier PDF",
            "url_video": "URL vidéo (YouTube ou lien externe)",
        }
        widgets = {
            "type_contenu": forms.Select(attrs={"class": INPUT_CLASS}),
            "texte": forms.Textarea(attrs={"class": INPUT_CLASS, "rows": 3, "placeholder": "Saisissez le texte de la leçon..."}),
            "fichier_pdf": forms.ClearableFileInput(attrs={"class": FILE_CLASS}),
            "url_video": forms.URLInput(attrs={"class": INPUT_CLASS, "placeholder": "https://..."}),
        }


class QuizForm(forms.ModelForm):
    class Meta:
        model = Quiz
        fields = ["titre", "duree_minutes", "nb_tentatives_max", "afficher_correction"]
        labels = {
            "titre": "Titre du quiz",
            "duree_minutes": "Durée conseillée (minutes, optionnel)",
            "nb_tentatives_max": "Nombre maximal de tentatives",
            "afficher_correction": "Afficher la correction après validation",
        }
        widgets = {
            "titre": forms.TextInput(attrs={"class": INPUT_CLASS, "placeholder": "Titre du quiz"}),
            "duree_minutes": forms.NumberInput(attrs={"class": INPUT_CLASS, "min": 1, "placeholder": "Optionnel"}),
            "nb_tentatives_max": forms.NumberInput(attrs={"class": INPUT_CLASS, "min": 1}),
            "afficher_correction": forms.CheckboxInput(attrs={"class": CHECKBOX_CLASS}),
        }


class QuestionForm(forms.ModelForm):
    class Meta:
        model = Question
        fields = ["enonce", "type_question", "points"]
        labels = {
            "enonce": "Énoncé de la question",
            "type_question": "Type",
            "points": "Points",
        }
        widgets = {
            "enonce": forms.Textarea(attrs={"class": INPUT_CLASS, "rows": 2, "placeholder": "Posez votre question..."}),
            "type_question": forms.Select(attrs={"class": INPUT_CLASS}),
            "points": forms.NumberInput(attrs={"class": INPUT_CLASS, "min": 1}),
        }
