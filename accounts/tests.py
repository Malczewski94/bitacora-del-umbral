from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from posts.tests import uploaded_image
from .models import Profile


class AccountTests(TestCase):
    def setUp(self):
        self.media = TemporaryDirectory()
        self.addCleanup(self.media.cleanup)
        self.override = override_settings(MEDIA_ROOT=self.media.name)
        self.override.enable()
        self.addCleanup(self.override.disable)
        self.user = get_user_model().objects.create_user(
            "jugador", password="Test-only!93245"
        )

    def test_registration_creates_profile_and_starts_session(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "nueva",
                "first_name": "Ana",
                "last_name": "Prueba",
                "password1": "Test-signup!76219",
                "password2": "Test-signup!76219",
            },
        )
        self.assertRedirects(response, reverse("accounts:profile"))
        user = get_user_model().objects.get(username="nueva")
        self.assertTrue(Profile.objects.filter(user=user).exists())
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_duplicate_user_and_mismatched_passwords_rejected(self):
        for username, password2 in [
            ("jugador", "Test-signup!76219"),
            ("nuevo", "Mismatch!84329"),
        ]:
            response = self.client.post(
                reverse("accounts:register"),
                {
                    "username": username,
                    "password1": "Test-signup!76219",
                    "password2": password2,
                },
            )
            self.assertEqual(response.status_code, 200)
            self.assertTrue(response.context["form"].errors)
        self.assertEqual(get_user_model().objects.count(), 1)

    def test_login_next_and_post_logout(self):
        target = reverse("posts:create")
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "jugador", "password": "Test-only!93245", "next": target},
        )
        self.assertRedirects(response, target)
        self.assertContains(self.client.get(reverse("posts:list")), "Mi perfil")
        self.assertEqual(self.client.get(reverse("accounts:logout")).status_code, 405)
        self.assertRedirects(
            self.client.post(reverse("accounts:logout")), reverse("posts:list")
        )
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertContains(self.client.get(reverse("posts:list")), "Creo mi cuenta")

    def test_bad_login_and_external_redirect_rejected(self):
        response = self.client.post(
            reverse("accounts:login"), {"username": "jugador", "password": "incorrecta"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)
        response = self.client.post(
            reverse("accounts:login"),
            {
                "username": "jugador",
                "password": "Test-only!93245",
                "next": "https://example.org/",
            },
        )
        self.assertRedirects(response, reverse("posts:list"))

    def test_profile_routes_require_login(self):
        for name in [
            "accounts:profile",
            "accounts:profile_edit",
            "accounts:password_change",
        ]:
            for method in [self.client.get, self.client.post]:
                self.assertEqual(method(reverse(name)).status_code, 302)

    def test_edit_profile_avatar_and_remove_avatar_without_changing_other_user(self):
        other = get_user_model().objects.create_user("otro")
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("accounts:profile")).status_code, 200)
        response = self.client.post(
            reverse("accounts:profile_edit"),
            {
                "first_name": "Tonny",
                "last_name": "Prueba",
                "bio": "Mi campaña",
                "avatar": uploaded_image(),
                "user": other.pk,
            },
        )
        self.assertRedirects(response, reverse("accounts:profile"))
        self.user.refresh_from_db()
        other.refresh_from_db()
        self.assertEqual(self.user.first_name, "Tonny")
        self.assertEqual(other.first_name, "")
        self.assertEqual(self.user.profile.bio, "Mi campaña")
        self.assertContains(
            self.client.get(reverse("accounts:profile")), self.user.profile.avatar.url
        )
        self.client.post(
            reverse("accounts:profile_edit"),
            {"first_name": "Tonny", "bio": "Mi campaña", "avatar-clear": "on"},
        )
        profile = Profile.objects.get(user=self.user)
        self.assertFalse(profile.avatar)
        self.assertContains(
            self.client.get(reverse("accounts:profile")), "Sin imagen de perfil"
        )

    def test_password_change_keeps_session(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("accounts:password_change"),
            {
                "old_password": "Test-only!93245",
                "new_password1": "Changed-test!92847",
                "new_password2": "Changed-test!92847",
            },
        )
        self.assertRedirects(response, reverse("accounts:password_done"))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("Changed-test!92847"))
        self.assertEqual(self.client.get(reverse("accounts:profile")).status_code, 200)

    def test_logout_requires_csrf(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        self.assertEqual(client.post(reverse("accounts:logout")).status_code, 403)
        self.assertIn("_auth_user_id", client.session)

    def test_empty_registration_shows_required_field_errors(self):
        response = self.client.post(reverse("accounts:register"), {})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].is_bound)
        for field in ["username", "password1", "password2"]:
            self.assertIn(field, response.context["form"].errors)
        self.assertEqual(get_user_model().objects.count(), 1)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_empty_profile_payload_clears_optional_text_and_keeps_avatar(self):
        self.user.first_name = "Nombre"
        self.user.last_name = "Apellido"
        self.user.save()
        profile = Profile.objects.create(
            user=self.user, bio="Mi biografía", avatar=uploaded_image()
        )
        image_name = profile.avatar.name
        self.client.force_login(self.user)
        response = self.client.post(reverse("accounts:profile_edit"), {})
        self.assertRedirects(response, reverse("accounts:profile"))
        self.user.refresh_from_db()
        profile.refresh_from_db()
        self.assertEqual(self.user.first_name, "")
        self.assertEqual(self.user.last_name, "")
        self.assertEqual(profile.bio, "")
        self.assertEqual(profile.avatar.name, image_name)


class AdminAccessTests(TestCase):
    def setUp(self):
        self.password = "Admin-test-only!58327"
        self.admin = get_user_model().objects.create_superuser(
            username="admin_prueba", email="admin@example.test", password=self.password
        )
        self.client = Client(enforce_csrf_checks=True)

    def submit(self, url, data):
        """Obtengo el token del formulario antes de enviar una operación autenticada."""
        self.client.get(
            reverse("admin:index") if url == reverse("admin:logout") else url
        )
        return self.client.post(
            url,
            {**data, "csrfmiddlewaretoken": self.client.cookies["csrftoken"].value},
        )

    def test_superuser_login_admin_crud_and_blog_profile(self):
        from posts.models import Post

        response = self.submit(
            reverse("admin:login"),
            {
                "username": self.admin.username,
                "password": self.password,
                "next": reverse("admin:index"),
            },
        )
        self.assertRedirects(response, reverse("admin:index"))
        for name in (
            "admin:posts_post_changelist",
            "admin:accounts_profile_changelist",
            "admin:auth_user_changelist",
        ):
            self.assertEqual(self.client.get(reverse(name)).status_code, 200)
        data = {
            "title": "Mi aventura de prueba",
            "content": "Mi sesión",
            "category": "aventuras",
            "author": self.admin.pk,
            "_save": "Guardar",
        }
        self.assertRedirects(
            self.submit(reverse("admin:posts_post_add"), data),
            reverse("admin:posts_post_changelist"),
        )
        post = Post.objects.get(title=data["title"])
        self.assertContains(self.client.get(post.get_absolute_url()), data["title"])
        data["title"] = "Mi aventura revisada"
        self.assertRedirects(
            self.submit(reverse("admin:posts_post_change", args=[post.pk]), data),
            reverse("admin:posts_post_changelist"),
        )
        post.refresh_from_db()
        self.assertEqual(post.title, data["title"])
        self.assertEqual(self.client.get(reverse("accounts:profile")).status_code, 200)
        self.assertTrue(Profile.objects.filter(user=self.admin).exists())
        self.assertRedirects(
            self.submit(
                reverse("admin:posts_post_delete", args=[post.pk]), {"post": "yes"}
            ),
            reverse("admin:posts_post_changelist"),
        )
        self.assertFalse(Post.objects.filter(pk=post.pk).exists())
        self.submit(reverse("admin:logout"), {})
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_anonymous_and_regular_user_cannot_access_admin(self):
        index = reverse("admin:index")
        self.assertRedirects(
            self.client.get(index), reverse("admin:login") + "?next=" + index
        )
        user = get_user_model().objects.create_user(
            "usuario_normal", password=self.password
        )
        response = self.submit(
            reverse("admin:login"),
            {"username": user.username, "password": self.password, "next": index},
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)
        self.client.force_login(user)
        self.assertEqual(self.client.get(index).status_code, 302)
        self.assertEqual(
            self.client.get(reverse("admin:posts_post_add")).status_code, 302
        )
