from django.test import TestCase
from django.urls import reverse


class PublicPageTests(TestCase):
    pages = (
        ("site:home", "site/home.html"),
        ("site:about", "site/nosotros.html"),
        ("site:events", "site/eventos.html"),
        ("site:volunteer", "site/voluntariado.html"),
        ("site:debate", "site/debate.html"),
        ("site:questions", "site/preguntas.html"),
        ("site:search", "site/buscador.html"),
    )

    def test_public_pages_render_with_shared_base_template(self):
        for route_name, template_name in self.pages:
            with self.subTest(route=route_name):
                response = self.client.get(reverse(route_name))

                self.assertEqual(response.status_code, 200)
                self.assertTemplateUsed(response, template_name)
                self.assertTemplateUsed(response, "base.html")

    def test_admin_has_an_independent_login_route(self):
        response = self.client.get("/admin/")

        self.assertEqual(response.status_code, 302)
        self.assertIn("/admin/login/", response.url)
