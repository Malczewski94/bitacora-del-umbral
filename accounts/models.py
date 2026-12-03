from django.conf import settings
from django.db import models


class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )
    bio = models.TextField("Mi biografía", max_length=600, blank=True)
    avatar = models.ImageField(
        "Mi imagen de perfil", upload_to="avatars/%Y/%m/", blank=True
    )

    def __str__(self):
        return self.user.username
