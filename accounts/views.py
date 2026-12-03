from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import redirect, render
from .forms import ProfileForm, RegisterForm, UserEditForm
from .models import Profile


def register(request):
    """Creo usuario y perfil en una transacción antes de iniciar la sesión."""
    if request.user.is_authenticated:
        return redirect("accounts:profile")
    form = RegisterForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            user = form.save()
            Profile.objects.create(user=user)
        login(request, user)
        messages.success(request, "Creé mi cuenta. Ya puedo publicar.")
        return redirect("accounts:profile")
    return render(request, "accounts/register.html", {"form": form})


@login_required
def profile(request):
    """Recupero el perfil propio y sus publicaciones, incluyendo usuarios creados por admin."""
    profile, _ = Profile.objects.get_or_create(user=request.user)
    return render(
        request,
        "accounts/profile.html",
        {
            "profile": profile,
            "posts": request.user.posts.select_related("author").all(),
        },
    )


@login_required
def profile_edit(request):
    """Valido ambos formularios antes de persistir usuario y perfil de forma atómica."""
    profile, _ = Profile.objects.get_or_create(user=request.user)
    user_form = UserEditForm(
        request.POST if request.method == "POST" else None, instance=request.user
    )
    profile_form = ProfileForm(
        data=request.POST if request.method == "POST" else None,
        files=request.FILES if request.method == "POST" else None,
        instance=profile,
    )
    if request.method == "POST":
        user_valid = user_form.is_valid()
        profile_valid = profile_form.is_valid()
        if user_valid and profile_valid:
            with transaction.atomic():
                user_form.save()
                profile_form.save()
            messages.success(request, "Actualicé mi perfil.")
            return redirect("accounts:profile")
    return render(
        request,
        "accounts/profile_edit.html",
        {"user_form": user_form, "profile_form": profile_form},
    )
