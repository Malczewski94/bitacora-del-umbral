from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from posts.forms import validate_image
from .models import Profile


class RegisterForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ["username", "first_name", "last_name"]


class UserEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name"]


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["bio", "avatar"]
        widgets = {"bio": forms.Textarea(attrs={"rows": 4})}
        help_texts = {
            "avatar": "Puedo subir una imagen JPG, PNG, WebP o GIF de hasta 5 MB."
        }

    def clean_avatar(self):
        """Reutilizo las restricciones de imagen para mantener consistente la carga de avatares."""
        return validate_image(self.cleaned_data.get("avatar"))
