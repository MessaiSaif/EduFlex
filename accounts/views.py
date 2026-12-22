from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from .forms import ProfileForm
from .models import Utilisateur


def login_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    next_url = request.GET.get("next") or request.POST.get("next") or ""

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        mot_de_passe = request.POST.get("password", "")

        user = authenticate(request, username=username, password=mot_de_passe)
        if user is not None:
            login(request, user)
            messages.success(
                request,
                f"Ravi de vous revoir, {user.first_name or user.username} ! Prêt à continuer ?",
            )
            if next_url and url_has_allowed_host_and_scheme(
                next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
            ):
                return redirect(next_url)
            return redirect("home")
        else:
            messages.error(request, "Nom d'utilisateur ou mot de passe incorrect.")

    return render(request, "accounts/login.html", {"next": next_url})


def logout_view(request):
    if request.user.is_authenticated:
        logout(request)
        messages.info(request, "À très bientôt sur EduFlex ! Prenez soin de vous.")
    return redirect("home")


def register_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()
        password = request.POST.get("password", "")
        role = request.POST.get("role", "etudiant")

        if not username or not password:
            messages.error(request, "Veuillez remplir au moins le nom d'utilisateur et le mot de passe.")
            return render(request, "accounts/register.html")

        if len(password) < 6:
            messages.error(request, "Le mot de passe doit contenir au moins 6 caractères.")
            return render(request, "accounts/register.html")

        if Utilisateur.objects.filter(username=username).exists():
            messages.error(request, "Ce nom d'utilisateur est déjà utilisé.")
            return render(request, "accounts/register.html")

        user = Utilisateur.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            role=role if role in ("etudiant", "enseignant") else "etudiant",
        )
        login(request, user)
        messages.success(
            request,
            f"Bienvenue au sein de la communauté EduFlex, {user.first_name or user.username} !",
        )
        return redirect("home")

    return render(request, "accounts/register.html")


@login_required
def profile_view(request):
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Votre profil a été mis à jour.")
            return redirect("profile")
        messages.error(request, "Veuillez vérifier les informations saisies.")
    else:
        form = ProfileForm(instance=request.user)

    return render(request, "accounts/profile.html", {"form": form})
