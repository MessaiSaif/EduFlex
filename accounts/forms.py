from django import forms

from .models import Utilisateur


INPUT_CLASS = (
    "w-full px-4 py-2.5 bg-[#FAF8F5] border border-[#ECE7DF] rounded-xl text-sm "
    "text-stone-800 placeholder-stone-400 focus:outline-none focus:ring-2 "
    "focus:ring-brand-500/20 focus:border-brand-500 transition"
)


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Utilisateur
        fields = ["first_name", "last_name", "email", "etablissement", "bio", "photo"]
        labels = {
            "first_name": "Prénom",
            "last_name": "Nom",
            "email": "Email",
            "etablissement": "Établissement",
            "bio": "Présentation",
            "photo": "Photo de profil",
        }
        widgets = {
            "first_name": forms.TextInput(attrs={"class": INPUT_CLASS, "placeholder": "Votre prénom"}),
            "last_name": forms.TextInput(attrs={"class": INPUT_CLASS, "placeholder": "Votre nom"}),
            "email": forms.EmailInput(attrs={"class": INPUT_CLASS, "placeholder": "adresse@exemple.com"}),
            "etablissement": forms.TextInput(attrs={"class": INPUT_CLASS, "placeholder": "Votre école ou université"}),
            "bio": forms.Textarea(attrs={"class": INPUT_CLASS, "rows": 3, "placeholder": "Quelques mots sur vous..."}),
            "photo": forms.ClearableFileInput(
                attrs={
                    "class": "block w-full text-xs text-stone-600 file:mr-3 file:py-2 file:px-4 "
                    "file:rounded-full file:border-0 file:text-xs file:font-semibold "
                    "file:bg-brand-50 file:text-brand-700 hover:file:bg-brand-100"
                }
            ),
        }
