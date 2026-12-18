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

    def test_section_navigation_is_available_only_on_home(self):
        home_response = self.client.get(reverse("site:home"))
        self.assertContains(home_response, 'aria-label="Navegación por secciones"')
        self.assertContains(home_response, 'aria-label="Sección anterior"')
        self.assertContains(home_response, 'aria-label="Sección siguiente"')
        self.assertContains(home_response, 'class="home-presentation"')
        self.assertContains(home_response, 'data-section-status')
        self.assertContains(home_response, 'src="/static/js/section_navigation.js"')
        self.assertEqual(home_response.content.decode().count("data-section-step"), 10)

        about_response = self.client.get(reverse("site:about"))
        self.assertNotContains(about_response, "data-section-navigation")
