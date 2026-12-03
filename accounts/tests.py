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
