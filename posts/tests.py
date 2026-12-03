from io import BytesIO
from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from PIL import Image

from .models import Post


def uploaded_image(name="imagen.png"):
    stream = BytesIO()
    Image.new("RGB", (32, 32), "purple").save(stream, format="PNG")
    return SimpleUploadedFile(name, stream.getvalue(), content_type="image/png")


class PostTests(TestCase):
    def setUp(self):
        self.media = TemporaryDirectory()
        self.addCleanup(self.media.cleanup)
        self.settings_override = override_settings(MEDIA_ROOT=self.media.name)
        self.settings_override.enable()
        self.addCleanup(self.settings_override.disable)
        self.author = get_user_model().objects.create_user(
            "autora", password="Test-only!93245"
        )
        self.other = get_user_model().objects.create_user(
            "lector", password="Test-only!93245"
        )
        self.post = Post.objects.create(
            title="Mi aventura", content="Un portal de obsidiana.", author=self.author
        )

    def test_anonymous_reads_list_detail_about_without_image(self):
        for url in [
            reverse("posts:list"),
            self.post.get_absolute_url(),
            reverse("posts:about"),
        ]:
            self.assertEqual(self.client.get(url).status_code, 200)
        self.assertContains(self.client.get(reverse("posts:list")), "cover-rol")
        self.assertNotContains(
            self.client.get(self.post.get_absolute_url()), "Edito mi publicación"
        )

    def test_all_write_routes_require_login_for_get_and_post(self):
        routes = [
            reverse("posts:create"),
            reverse("posts:update", args=[self.post.slug]),
            reverse("posts:delete", args=[self.post.slug]),
        ]
        for url in routes:
            for method in (self.client.get, self.client.post):
                response = method(url)
                self.assertEqual(response.status_code, 302)
                self.assertTrue(
                    response.url.startswith(reverse("accounts:login") + "?next=")
                )
        self.assertEqual(Post.objects.count(), 1)

    def test_full_crud_with_upload_replacement_removal_and_delete_confirmation(self):
        self.client.force_login(self.author)
        response = self.client.post(
            reverse("posts:create"),
            {
                "title": "Nueva entrada",
                "content": "Mi contenido",
                "category": "aventuras",
                "image": uploaded_image(),
                "author": self.other.pk,
            },
        )
        post = Post.objects.get(title="Nueva entrada")
        self.assertRedirects(response, post.get_absolute_url())
        self.assertEqual(post.author, self.author)
        self.assertTrue(post.image.storage.exists(post.image.name))
        self.assertContains(self.client.get(post.get_absolute_url()), post.image.url)
        original_slug = post.slug
        response = self.client.post(
            reverse("posts:update", args=[post.slug]),
            {
                "title": "Título editado",
                "content": "Texto editado",
                "category": "rol",
                "image": uploaded_image("nueva.png"),
            },
        )
        self.assertEqual(response.status_code, 302)
        post.refresh_from_db()
        self.assertEqual(post.title, "Título editado")
        self.assertEqual(post.slug, original_slug)
        self.assertIn("nueva", post.image.name)
        self.client.post(
            reverse("posts:update", args=[post.slug]),
            {
                "title": post.title,
                "content": post.content,
                "category": "rol",
                "image-clear": "on",
            },
        )
        post.refresh_from_db()
        self.assertFalse(post.image)
        self.assertEqual(self.client.get(post.get_absolute_url()).status_code, 200)
        delete_url = reverse("posts:delete", args=[post.slug])
        self.assertEqual(self.client.get(delete_url).status_code, 200)
        self.assertTrue(Post.objects.filter(pk=post.pk).exists())
        self.assertRedirects(self.client.post(delete_url), reverse("posts:list"))
        self.assertFalse(Post.objects.filter(pk=post.pk).exists())

    def test_other_user_cannot_edit_or_delete_by_direct_url(self):
        self.client.force_login(self.other)
        for route in ("posts:update", "posts:delete"):
            url = reverse(route, args=[self.post.slug])
            self.assertEqual(self.client.get(url).status_code, 404)
            self.assertEqual(
                self.client.post(
                    url, {"title": "Ataque", "content": "Cambio", "category": "rol"}
                ).status_code,
                404,
            )
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "Mi aventura")

    def test_invalid_form_and_fake_image_do_not_create_posts(self):
        self.client.force_login(self.author)
        response = self.client.post(
            reverse("posts:create"), {"title": "", "content": "", "category": "rol"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors)
        response = self.client.post(
            reverse("posts:create"),
            {
                "title": "Prueba",
                "content": "Prueba",
                "category": "rol",
                "image": SimpleUploadedFile(
                    "falso.png", b"not-an-image", content_type="image/png"
                ),
            },
        )
        self.assertIn("image", response.context["form"].errors)
        self.assertEqual(Post.objects.count(), 1)

    def test_search_matches_title_content_and_has_empty_state(self):
        for query in ("aventura", "obsidiana", "AVENTURA"):
            response = self.client.get(reverse("posts:list"), {"q": query})
            self.assertContains(response, self.post.title)
            self.assertEqual(response.context["page_obj"].paginator.count, 1)
        response = self.client.get(reverse("posts:list"), {"q": "no-coincide"})
        self.assertContains(response, "No encontré coincidencias")

    def test_category_filter_pagination_and_invalid_page(self):
        for index in range(8):
            Post.objects.create(
                title=f"Aventura {index}",
                content="Exploracion",
                category="aventuras",
                author=self.author,
            )
        response = self.client.get(
            reverse("posts:list"),
            {"categoria": "aventuras", "q": "Exploracion", "page": 2},
        )
        self.assertEqual(len(response.context["page_obj"]), 2)
        self.assertContains(response, "q=Exploracion&amp;categoria=aventuras")
        self.assertEqual(
            self.client.get(reverse("posts:list"), {"page": "invalid"}).status_code, 200
        )

    def test_csrf_required_for_mutations(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.author)
        response = client.post(reverse("posts:delete", args=[self.post.slug]))
        self.assertEqual(response.status_code, 403)
        self.assertTrue(Post.objects.filter(pk=self.post.pk).exists())

    def test_content_is_escaped(self):
        self.post.content = '<script>alert("unsafe")</script>'
        self.post.save()
        response = self.client.get(self.post.get_absolute_url())
        self.assertNotContains(response, "<script>alert(")
        self.assertContains(response, "&lt;script&gt;")

    def test_duplicate_titles_have_unique_stable_slugs(self):
        second = Post.objects.create(
            title=self.post.title, content="Otro", author=self.author
        )
        self.assertNotEqual(second.slug, self.post.slug)
        self.assertEqual(self.client.get(second.get_absolute_url()).status_code, 200)

    def test_demo_is_repeatable_and_includes_image_and_no_image(self):
        from io import StringIO

        call_command("seed_demo", username=self.author.username, stdout=StringIO())
        total = Post.objects.count()
        call_command("seed_demo", username=self.author.username, stdout=StringIO())
        self.assertEqual(total, Post.objects.count())
        self.assertEqual(Post.objects.exclude(image="").count(), 2)
        self.assertTrue(Post.objects.filter(image="").exists())

    @override_settings(DEBUG=False)
    def test_friendly_404(self):
        response = self.client.get("/una-pagina-inexistente/")
        self.assertEqual(response.status_code, 404)
        self.assertContains(response, "No encontré esta página", status_code=404)

    def test_empty_post_payload_shows_errors_without_changing_posts(self):
        self.client.force_login(self.author)
        for url in [
            reverse("posts:create"),
            reverse("posts:update", args=[self.post.slug]),
        ]:
            with self.subTest(url=url):
                response = self.client.post(url, {})
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.context["form"].is_bound)
                self.assertIn("title", response.context["form"].errors)
                self.assertIn("content", response.context["form"].errors)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "Mi aventura")
        self.assertEqual(Post.objects.count(), 1)

    def test_upload_limits_apply_to_posts_and_avatars(self):
        self.client.force_login(self.author)
        bitmap = BytesIO()
        Image.new("RGB", (16, 16), "blue").save(bitmap, format="BMP")
        cases = [
            (
                "grande.png",
                uploaded_image().read() + b"0" * (5 * 1024 * 1024),
                "image/png",
                "5 MB",
            ),
            ("imagen.bmp", bitmap.getvalue(), "image/bmp", "JPG, PNG, WebP o GIF"),
        ]
        for filename, content, mime, error in cases:
            with self.subTest(filename=filename):
                response = self.client.post(
                    reverse("posts:create"),
                    {
                        "title": "Prueba",
                        "content": "Mi contenido",
                        "category": "rol",
                        "image": SimpleUploadedFile(
                            filename, content, content_type=mime
                        ),
                    },
                )
                self.assertIn(error, response.context["form"].errors["image"][0])
                response = self.client.post(
                    reverse("accounts:profile_edit"),
                    {
                        "bio": "Mi perfil",
                        "avatar": SimpleUploadedFile(
                            filename, content, content_type=mime
                        ),
                    },
                )
                self.assertIn(
                    error, response.context["profile_form"].errors["avatar"][0]
                )
        self.assertEqual(Post.objects.count(), 1)
        self.assertFalse(self.author.profile.avatar)
