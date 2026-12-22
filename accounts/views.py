from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from .models import Utilisateur


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        mot_de_passe = request.POST.get('password', '')

        user = authenticate(request, username=username, password=mot_de_passe)
        if user is not None:
            login(request, user)
            messages.success(request, f"Ravi de vous revoir, {user.first_name or user.username} ! Prêt à continuer d'apprendre ?")
            next_url = request.GET.get('next') or request.POST.get('next') or 'home'
            return redirect(next_url)
        else:
            messages.error(request, "Nom d'utilisateur ou mot de passe incorrect.")

    return render(request, 'accounts/login.html')


def logout_view(request):
    logout(request)
    messages.info(request, "À très bientôt sur EduFlex ! Prenez soin de vous.")
    return redirect('home')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        password = request.POST.get('password', '')
        role = request.POST.get('role', 'etudiant')

        if not username or not password:
            messages.error(request, "Veuillez remplir au moins le nom d'utilisateur et le mot de passe.")
            return render(request, 'accounts/register.html')

        if Utilisateur.objects.filter(username=username).exists():
            messages.error(request, "Ce nom d'utilisateur est déjà utilisé.")
            return render(request, 'accounts/register.html')

        user = Utilisateur.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            role=role if role in ['etudiant', 'enseignant'] else 'etudiant',
        )
        login(request, user)
        messages.success(request, f"Bienvenue au sein de la communauté EduFlex, {user.first_name or user.username} !")
        return redirect('home')

    return render(request, 'accounts/register.html')
