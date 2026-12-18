from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from unittest.mock import patch


class PublicPageTests(TestCase):
    pages = (
        ("site:home", "site/home.html"),
        ("site:about", "site/nosotros.html"),
        ("site:events", "site/eventos.html"),
        ("site:volunteer", "site/voluntariado.html"),
        ("site:debate", "debate/home.html"),
        ("site:questions", "site/preguntas.html"),
        ("site:search", "site/buscador.html"),
    )

    def setUp(self):
        patcher = patch(
            "apps.debate.views.fetch_news",
            return_value={
                "articles": [],
                "updated_at": timezone.now(),
                "topic": "all",
            },
        )
        patcher.start()
        self.addCleanup(patcher.stop)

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

    def test_home_renders_supplied_identity_sections_in_order(self):
        response = self.client.get(reverse("site:home"))
        content = response.content.decode()
        sections = (
            "identity-hero",
            "identity-who",
            "identity-origin",
            "identity-mission",
            "identity-objective",
            "identity-values",
        )

        positions = [content.index(f'id="{section}"') for section in sections]
        self.assertEqual(positions, sorted(positions))
        self.assertContains(response, "¿Qué es FORAJ?")
        self.assertContains(response, "Nació en una escuela")
        self.assertContains(response, "Integridad, respeto y empatía")
        self.assertContains(response, "Hoy te necesitamos para hacer un cambio.")
        self.assertNotContains(response, "fonts.googleapis.com")
        self.assertContains(response, "v0.1-alpha")
        self.assertContains(response, "En desarrollo")
        self.assertContains(response, 'href="https://github.com/FORAJ-AREASYSTEMS/paginaweb"')
        self.assertContains(response, 'href="https://www.instagram.com/foraj.ok/"')

    def test_section_navigation_is_available_on_every_public_page(self):
        for route_name, _ in self.pages:
            with self.subTest(route=route_name):
                response = self.client.get(reverse(route_name))
                content = response.content.decode()

                self.assertContains(response, 'aria-label="Navegación por secciones"')
                self.assertContains(response, 'aria-label="Sección anterior"')
                self.assertContains(response, 'aria-label="Sección siguiente"')
                self.assertContains(response, 'data-section-status')
                self.assertContains(
                    response,
                    'src="/static/js/section_navigation.js"',
                )
                self.assertGreaterEqual(content.count("data-section-step"), 2)

        home_response = self.client.get(reverse("site:home"))
        self.assertContains(
            home_response,
            '<body class="section-presentation home-presentation">',
        )
        self.assertEqual(home_response.content.decode().count("data-section-step"), 7)

    def test_related_content_is_grouped_to_avoid_sparse_navigation_steps(self):
        expected_steps = {
            "site:home": 7,
            "site:about": 7,
            "site:events": 2,
            "site:volunteer": 2,
            "site:debate": 2,
            "site:questions": 2,
            "site:search": 2,
        }

        for route_name, expected in expected_steps.items():
            with self.subTest(route=route_name):
                response = self.client.get(reverse(route_name))
                step_count = response.content.decode().count("data-section-step")

                self.assertEqual(step_count, expected)
