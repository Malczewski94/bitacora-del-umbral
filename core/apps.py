from django.apps import AppConfig


class CoreConfig(AppConfig):
    name = "core"

    def ready(self):
        """Registro los receptores una vez inicializado el registro de modelos."""
        from . import signals  # noqa: F401
