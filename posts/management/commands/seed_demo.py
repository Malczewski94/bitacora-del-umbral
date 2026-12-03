from io import BytesIO
import json
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from PIL import Image, ImageDraw

from posts.models import Post


class Command(BaseCommand):
    help = "Creo tres publicaciones de ejemplo para un usuario existente, sin modificar sus entradas."

    def add_arguments(self, parser):
        """Exijo un usuario existente para no generar credenciales predeterminadas."""
        parser.add_argument("--username", required=True)

    def handle(self, *args, **options):
        """Cargo artículos de ejemplo sin sobrescribir publicaciones existentes."""
        try:
            author = get_user_model().objects.get(username=options["username"])
        except get_user_model().DoesNotExist as exc:
            raise CommandError(
                "Primero creo mi cuenta desde la web o con createsuperuser."
            ) from exc
        source = Path(__file__).resolve().parents[2] / "data" / "demo_posts.json"
        samples = json.loads(source.read_text(encoding="utf-8"))
        count = 0
        for index, sample in enumerate(samples):
            title, category, content = (
                sample["title"],
                sample["category"],
                sample["content"],
            )
            post, created = Post.objects.get_or_create(
                author=author,
                title=title,
                defaults={"category": category, "content": content},
            )
            if not created:
                continue
            count += 1
            if index < 2:
                canvas = Image.new(
                    "RGB", (1200, 700), "#41394f" if index == 0 else "#304b50"
                )
                draw = ImageDraw.Draw(canvas)
                color = "#bba4d7" if index == 0 else "#9fc4b8"
                for radius in range(100, 450, 60):
                    draw.ellipse(
                        (600 - radius, 350 - radius, 600 + radius, 350 + radius),
                        outline=color,
                        width=2,
                    )
                draw.polygon(
                    [(600, 140), (810, 350), (600, 560), (390, 350)], fill=color
                )
                draw.polygon(
                    [(600, 240), (710, 350), (600, 460), (490, 350)], fill="#353145"
                )
                output = BytesIO()
                canvas.save(output, format="PNG")
                post.image.save(
                    f"ejemplo-{category}.png", ContentFile(output.getvalue())
                )
        self.stdout.write(
            self.style.SUCCESS(
                f"Creé {count} publicaciones de ejemplo para {author.username}."
            )
        )
