from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class Post(models.Model):
    class Category(models.TextChoices):
        ROLEPLAY = "rol", "Juegos de rol"
        TECHNOLOGY = "tecnologia", "Tecnología"
        RESOURCES = "recursos", "Recursos de mesa"

    title = models.CharField("Título", max_length=180)
    slug = models.SlugField(max_length=200, unique=True, editable=False)
    content = models.TextField("Contenido")
    category = models.CharField("Categoría", max_length=20, choices=Category.choices, default=Category.ROLEPLAY)
    image = models.ImageField("Imagen", upload_to="posts/%Y/%m/", blank=True)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="posts", verbose_name="Autor")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "-pk"]
        verbose_name = "publicación"
        verbose_name_plural = "publicaciones"

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            from uuid import uuid4
            self.slug = f"{slugify(self.title)[:155] or 'publicacion'}-{uuid4().hex[:12]}"
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("posts:detail", kwargs={"slug": self.slug})
