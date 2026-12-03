from io import BytesIO

from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from PIL import Image, ImageDraw

from posts.models import Post


class Command(BaseCommand):
    help = "Creo tres publicaciones de ejemplo para un usuario existente, sin modificar sus entradas."

    def add_arguments(self, parser):
        parser.add_argument("--username", required=True)

    def handle(self, *args, **options):
        try:
            author = get_user_model().objects.get(username=options["username"])
        except get_user_model().DoesNotExist as exc:
            raise CommandError("Primero creo mi cuenta desde la web o con createsuperuser.") from exc
        samples = [
            ("Preparo una sesión de rol sin escribir una novela", "rol", "Antes de mi próxima partida, preparo una situación que pueda cambiar. Defino qué quiere cada personaje, qué recursos tiene y qué sucede si nadie interviene.\n\nAnoto tres lugares con detalles que puedo describir en voz alta: una campana que suena sin viento, un mapa con una ruta borrada y una puerta cerrada desde afuera. Cada detalle puede abrir una conversación o una decisión.\n\nReservo espacio para lo inesperado. Si una idea de la mesa cambia el rumbo de la sesión, adapto las consecuencias y conservo los objetivos de los personajes. Mi preparación me ayuda a improvisar."),
            ("Uso Python para ordenar mis notas de campaña", "tecnologia", "Mi archivo de campaña empieza con una estructura simple: personajes, lugares y sesiones. Uso nombres consistentes para encontrar una nota sin abrir diez carpetas.\n\nCuando una tarea se repite, pienso si puedo automatizarla. Un pequeño script puede listar archivos, detectar nombres duplicados o crear el índice de una sesión. Antes de modificar mis notas, hago una copia.\n\nPrefiero una herramienta pequeña que entiendo y puedo mantener. En este blog uso Django para guardar publicaciones, organizar imágenes y buscar ideas por su título o contenido."),
            ("Mi lista breve para la próxima partida", "recursos", "Antes de sentarme a dirigir, reviso mis apuntes y preparo lo esencial.\n\nTengo a mano los nombres de los personajes, sus objetivos y las consecuencias pendientes. Elijo dos o tres detalles sensoriales para cada lugar importante.\n\nPreparo las reglas que probablemente necesite y dejo marcadas las páginas de consulta. También reviso los acuerdos de la mesa y los temas que prefiero dejar afuera.\n\nEsta entrada no tiene imagen: uso el diseño alternativo del blog para conservar una presentación clara."),
        ]
        count = 0
        for index, (title, category, content) in enumerate(samples):
            post, created = Post.objects.get_or_create(author=author, title=title, defaults={"category": category, "content": content})
            if not created:
                continue
            count += 1
            if index < 2:
                canvas = Image.new("RGB", (1200, 700), "#41394f" if index == 0 else "#304b50")
                draw = ImageDraw.Draw(canvas)
                color = "#bba4d7" if index == 0 else "#9fc4b8"
                for radius in range(100, 450, 60):
                    draw.ellipse((600-radius, 350-radius, 600+radius, 350+radius), outline=color, width=2)
                draw.polygon([(600, 140), (810, 350), (600, 560), (390, 350)], fill=color)
                draw.polygon([(600, 240), (710, 350), (600, 460), (490, 350)], fill="#353145")
                output = BytesIO()
                canvas.save(output, format="PNG")
                post.image.save(f"ejemplo-{category}.png", ContentFile(output.getvalue()))
        self.stdout.write(self.style.SUCCESS(f"Creé {count} publicaciones de ejemplo para {author.username}."))
