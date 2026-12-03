from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.db import transaction
from django.test import TransactionTestCase, override_settings

from accounts.models import Profile
from posts.models import Post
from posts.tests import uploaded_image


class ImageCleanupTests(TransactionTestCase):
    def setUp(self):
        self.media = TemporaryDirectory()
        self.addCleanup(self.media.cleanup)
        setting = override_settings(MEDIA_ROOT=self.media.name)
        setting.enable()
        self.addCleanup(setting.disable)
        self.user = get_user_model().objects.create_user("media_author")

    def post(self, filename="original.png"):
        return Post.objects.create(
            author=self.user,
            title="Prueba de archivos",
            content="Contenido",
            image=uploaded_image(filename),
        )

    def test_replacement_deletes_old_file_after_commit(self):
        post = self.post()
        name, storage = post.image.name, post.image.storage
        with transaction.atomic():
            post.image = uploaded_image("replacement.png")
            post.save()
            self.assertTrue(storage.exists(name))
        self.assertFalse(storage.exists(name))
        self.assertTrue(storage.exists(post.image.name))

    def test_clearing_image_deletes_file(self):
        post = self.post()
        name, storage = post.image.name, post.image.storage
        post.image = ""
        post.save()
        self.assertFalse(storage.exists(name))

    def test_text_edit_preserves_file(self):
        post = self.post()
        name, storage = post.image.name, post.image.storage
        post.title = "Otro título"
        post.save()
        self.assertTrue(storage.exists(name))

    def test_rollback_preserves_previous_image(self):
        post = self.post()
        name, storage = post.image.name, post.image.storage
        with self.assertRaises(ValueError):
            with transaction.atomic():
                post.image = uploaded_image("rolled-back.png")
                post.save()
                raise ValueError("Rollback de prueba")
        post.refresh_from_db()
        self.assertEqual(post.image.name, name)
        self.assertTrue(storage.exists(name))

    def test_rollback_preserves_deleted_post_and_file(self):
        post = self.post()
        pk, name, storage = post.pk, post.image.name, post.image.storage
        with self.assertRaises(ValueError):
            with transaction.atomic():
                post.delete()
                raise ValueError("Rollback de prueba")
        self.assertTrue(Post.objects.filter(pk=pk).exists())
        self.assertTrue(storage.exists(name))

    def test_shared_file_survives_until_last_reference_is_deleted(self):
        post = self.post()
        name, storage = post.image.name, post.image.storage
        profile = Profile.objects.create(user=self.user, avatar=name)
        post.delete()
        self.assertTrue(storage.exists(name))
        profile.delete()
        self.assertFalse(storage.exists(name))

    def test_avatar_replacement_and_clearing(self):
        profile = Profile.objects.create(user=self.user, avatar=uploaded_image())
        old_name, storage = profile.avatar.name, profile.avatar.storage
        profile.avatar = uploaded_image("next-avatar.png")
        profile.save()
        self.assertFalse(storage.exists(old_name))
        new_name = profile.avatar.name
        self.assertTrue(storage.exists(new_name))
        profile.avatar = ""
        profile.save()
        self.assertFalse(storage.exists(new_name))

    def test_bulk_delete_removes_files(self):
        posts = [self.post("one.png"), self.post("two.png")]
        files = [(p.image.name, p.image.storage) for p in posts]
        Post.objects.all().delete()
        for name, storage in files:
            self.assertFalse(storage.exists(name))

    def test_cascade_delete_removes_post_image_and_avatar(self):
        post = self.post()
        profile = Profile.objects.create(user=self.user, avatar=uploaded_image())
        files = [
            (post.image.name, post.image.storage),
            (profile.avatar.name, profile.avatar.storage),
        ]
        self.user.delete()
        for name, storage in files:
            self.assertFalse(storage.exists(name))

    def test_storage_failure_is_logged_without_reverting_database(self):
        post = self.post()
        pk, storage = post.pk, post.image.storage
        with patch.object(storage, "delete", side_effect=OSError("Storage de prueba")):
            with self.assertLogs("django.db.backends.base", level="ERROR"):
                post.delete()
        self.assertFalse(Post.objects.filter(pk=pk).exists())

    def test_partial_save_preserves_persisted_image(self):
        post = self.post()
        name, storage = post.image.name, post.image.storage
        post.image = ""
        post.title = "Cambio parcial"
        post.save(update_fields=["title"])
        post.refresh_from_db()
        self.assertEqual(post.image.name, name)
        self.assertTrue(storage.exists(name))
