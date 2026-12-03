from django import forms
from .models import Post


def validate_image(image):
    """Valido tamaño y formato real sobre el archivo ya verificado por ImageField."""
    if image and hasattr(image, "content_type"):
        if image.size > 5 * 1024 * 1024:
            raise forms.ValidationError("Elijo una imagen de hasta 5 MB.")
        if image.image.format not in {"JPEG", "PNG", "WEBP", "GIF"}:
            raise forms.ValidationError("Elijo una imagen JPG, PNG, WebP o GIF.")
    return image


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ["title", "category", "content", "image"]
        widgets = {
            "content": forms.Textarea(
                attrs={"rows": 12, "placeholder": "Comparto mi próxima idea…"}
            )
        }
        help_texts = {
            "image": "Puedo subir JPG, PNG, WebP o GIF de hasta 5 MB. La imagen es opcional."
        }

    def clean_image(self):
        """Aplico las restricciones comunes al campo opcional de portada."""
        return validate_image(self.cleaned_data.get("image"))
