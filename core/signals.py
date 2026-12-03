from django.apps import apps
from django.db import transaction
from django.db.models.signals import post_delete, post_save, pre_save
from django.dispatch import receiver

IMAGE_FIELDS = {"posts.post": "image", "accounts.profile": "avatar"}


def delete_after_commit(name, storage, using):
    """Difiero el borrado y conservo archivos referenciados por otro registro."""
    if not name:
        return

    def delete_unreferenced():
        for model_label, field_name in IMAGE_FIELDS.items():
            model = apps.get_model(model_label)
            if model.objects.using(using).filter(**{field_name: name}).exists():
                return
        storage.delete(name)

    # El almacenamiento no participa en el rollback de la base de datos.
    transaction.on_commit(delete_unreferenced, using=using, robust=True)


@receiver(pre_save, sender="posts.Post")
@receiver(pre_save, sender="accounts.Profile")
def remember_previous_image(
    sender, instance, using, raw=False, update_fields=None, **kwargs
):
    """Capturo el archivo persistido antes de reemplazar o vaciar el campo."""
    instance._previous_image = None
    if raw or not instance.pk:
        return
    field_name = IMAGE_FIELDS[sender._meta.label_lower]
    if update_fields is not None and field_name not in update_fields:
        return
    previous = sender.objects.using(using).filter(pk=instance.pk).first()
    if previous is not None:
        old_file = getattr(previous, field_name)
        current_file = getattr(instance, field_name)
        if old_file and old_file.name != current_file.name:
            instance._previous_image = (old_file.name, old_file.storage)


@receiver(post_save, sender="posts.Post")
@receiver(post_save, sender="accounts.Profile")
def remove_replaced_image(sender, instance, using, raw=False, **kwargs):
    """Programo la limpieza solo después de persistir el registro nuevo."""
    previous = instance.__dict__.pop("_previous_image", None)
    if not raw and previous:
        delete_after_commit(*previous, using=using)


@receiver(post_delete, sender="posts.Post")
@receiver(post_delete, sender="accounts.Profile")
def remove_deleted_image(sender, instance, using, **kwargs):
    """Limpio archivos de bajas individuales, masivas y en cascada."""
    file = getattr(instance, IMAGE_FIELDS[sender._meta.label_lower])
    if file:
        delete_after_commit(file.name, file.storage, using)
