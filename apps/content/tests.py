from datetime import timedelta
from io import BytesIO

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, transaction
from django.forms import modelform_factory
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from .models import (
    Event,
    FrequentlyAskedQuestion,
    InstitutionalContent,
    VolunteerOpportunity,
)
from .validators import MAX_EVENT_IMAGE_BYTES, validate_event_image


class ContentModelTests(TestCase):
    def test_all_content_models_support_orm_crud(self):
        event = Event.objects.create(
            name="Evento ficticio de prueba",
            description="Descripción de prueba sin datos personales.",
            event_date=timezone.now() + timedelta(days=3),
            location="Ubicación de prueba",
        )
        event.name = "Evento actualizado"
        event.save()
        self.assertEqual(Event.objects.get(pk=event.pk).name, "Evento actualizado")

        opportunity = VolunteerOpportunity.objects.create(
            name="Convocatoria de prueba",
            description="Texto ficticio.",
            requirements="Requisitos ficticios.",
            published_at=timezone.now(),
        )
        question = FrequentlyAskedQuestion.objects.create(
            question="Pregunta ficticia",
            answer="Respuesta ficticia.",
            category=FrequentlyAskedQuestion.Category.OTHER,
        )
        content = InstitutionalContent.objects.create(
            title="Contenido de prueba",
            description="Texto ficticio.",
            category=InstitutionalContent.Category.OTHER,
        )

        self.assertEqual(VolunteerOpportunity.objects.get(pk=opportunity.pk), opportunity)
        self.assertEqual(FrequentlyAskedQuestion.objects.get(pk=question.pk), question)
        self.assertEqual(InstitutionalContent.objects.get(pk=content.pk), content)

        event.delete()
        opportunity.delete()
        question.delete()
        content.delete()
        self.assertFalse(Event.objects.exists())
        self.assertFalse(VolunteerOpportunity.objects.exists())
        self.assertFalse(FrequentlyAskedQuestion.objects.exists())
        self.assertFalse(InstitutionalContent.objects.exists())

    def test_invalid_event_status_is_rejected_by_model_and_database(self):
        event = Event(
            name="Estado inválido",
            description="Prueba.",
            event_date=timezone.now(),
            location="Prueba",
            status="unknown",
        )
        with self.assertRaises(ValidationError):
            event.full_clean()

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Event.objects.create(
                    name="Estado inválido",
                    description="Prueba.",
                    event_date=timezone.now(),
                    location="Prueba",
                    status="unknown",
                )

    def test_event_image_rejects_bad_data_size_and_extension_mismatch(self):
        invalid_image = SimpleUploadedFile(
            "event.png",
            b"not an image",
            content_type="image/png",
        )
        with self.assertRaises(ValidationError):
            validate_event_image(invalid_image)

        oversized_image = SimpleUploadedFile(
            "event.png",
            b"x" * (MAX_EVENT_IMAGE_BYTES + 1),
            content_type="image/png",
        )
        with self.assertRaises(ValidationError):
            validate_event_image(oversized_image)

        buffer = BytesIO()
        Image.new("RGB", (2, 2), color="orange").save(buffer, format="PNG")
        mismatched_image = SimpleUploadedFile(
            "event.jpg",
            buffer.getvalue(),
            content_type="image/jpeg",
        )
        with self.assertRaises(ValidationError):
            validate_event_image(mismatched_image)

    def test_valid_raster_event_image_is_accepted(self):
        buffer = BytesIO()
        Image.new("RGB", (2, 2), color="orange").save(buffer, format="PNG")
        upload = SimpleUploadedFile(
            "event.png",
            buffer.getvalue(),
            content_type="image/png",
        )

        validate_event_image(upload)

    def test_server_side_form_accepts_a_valid_raster_image(self):
        buffer = BytesIO()
        Image.new("RGB", (2, 2), color="orange").save(buffer, format="PNG")
        EventForm = modelform_factory(Event, fields="__all__")
        form = EventForm(
            data={
                "name": "Evento ficticio",
                "description": "Descripción válida.",
                "event_date": (timezone.now() + timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S"),
                "location": "Ubicación de prueba",
                "status": Event.Status.UPCOMING,
                "is_published": "",
            },
            files={
                "image": SimpleUploadedFile(
                    "event.png",
                    buffer.getvalue(),
                    content_type="image/png",
                )
            },
        )

        self.assertTrue(form.is_valid(), form.errors)

    def test_server_side_event_form_rejects_overlong_description_and_invalid_image(self):
        EventForm = modelform_factory(Event, fields="__all__")
        form_data = {
            "name": "Evento ficticio",
            "description": "x" * 10_001,
            "event_date": (timezone.now() + timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S"),
            "location": "Ubicación de prueba",
            "status": Event.Status.UPCOMING,
            "is_published": False,
        }
        form = EventForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn("description", form.errors)

        invalid_image_form = EventForm(
            data={**form_data, "description": "Texto válido."},
            files={
                "image": SimpleUploadedFile(
                    "script.svg",
                    b"<svg><script>alert(1)</script></svg>",
                    content_type="image/svg+xml",
                )
            },
        )
        self.assertFalse(invalid_image_form.is_valid())
        self.assertIn("image", invalid_image_form.errors)


class ContentRoleTests(TestCase):
    def test_content_groups_follow_least_privilege(self):
        administrator = Group.objects.get(name="Administrador")
        editor = Group.objects.get(name="Editor institucional")
        moderator = Group.objects.get(name="Moderador")

        administrator_codenames = set(
            administrator.permissions.values_list("codename", flat=True)
        )
        editor_codenames = set(editor.permissions.values_list("codename", flat=True))
        moderator_codenames = set(moderator.permissions.values_list("codename", flat=True))

        self.assertIn("delete_event", administrator_codenames)
        self.assertIn("add_event", editor_codenames)
        self.assertNotIn("delete_event", editor_codenames)
        self.assertEqual(moderator_codenames, {"view_frequentlyaskedquestion"})


class PublicAndAdminSecurityTests(TestCase):
    def test_public_views_are_read_only(self):
        for route_name in (
            "site:home",
            "site:about",
            "site:events",
            "site:volunteer",
            "site:debate",
            "site:questions",
            "site:search",
        ):
            with self.subTest(route=route_name):
                response = self.client.post(reverse(route_name), {"unexpected": "value"})
                self.assertEqual(response.status_code, 405)

    def test_draft_content_is_hidden_and_published_content_is_escaped(self):
        InstitutionalContent.objects.create(
            title="Borrador interno",
            description="No debe publicarse",
            category=InstitutionalContent.Category.HISTORY,
        )
        published = InstitutionalContent.objects.create(
            title="Contenido aprobado",
            description="<script>alert(1)</script>",
            category=InstitutionalContent.Category.MISSION,
            publication_status=InstitutionalContent.PublicationStatus.PUBLISHED,
        )

        response = self.client.get(reverse("site:about"))

        self.assertNotContains(response, "Borrador interno")
        self.assertContains(response, published.title)
        self.assertContains(response, "&lt;script&gt;alert(1)&lt;/script&gt;")

    def test_draft_events_opportunities_and_questions_are_not_public(self):
        Event.objects.create(
            name="Evento privado",
            description="Borrador",
            event_date=timezone.now() + timedelta(days=1),
            location="Ubicación privada",
        )
        VolunteerOpportunity.objects.create(
            name="Convocatoria privada",
            description="Borrador",
            requirements="Borrador",
            published_at=timezone.now(),
        )
        FrequentlyAskedQuestion.objects.create(
            question="Pregunta privada",
            answer="Respuesta privada",
            category=FrequentlyAskedQuestion.Category.OTHER,
        )

        self.assertNotContains(self.client.get(reverse("site:events")), "Evento privado")
        self.assertNotContains(
            self.client.get(reverse("site:volunteer")),
            "Convocatoria privada",
        )
        self.assertNotContains(
            self.client.get(reverse("site:questions")),
            "Pregunta privada",
        )

    def test_published_records_render_on_public_pages(self):
        Event.objects.create(
            name="Evento publicado",
            description="Descripción pública.",
            event_date=timezone.now() + timedelta(days=1),
            location="Lugar publicado",
            is_published=True,
        )
        VolunteerOpportunity.objects.create(
            name="Convocatoria publicada",
            description="Descripción pública.",
            requirements="Requisitos publicados.",
            published_at=timezone.now(),
            is_published=True,
        )
        FrequentlyAskedQuestion.objects.create(
            question="Pregunta publicada",
            answer="Respuesta publicada.",
            category=FrequentlyAskedQuestion.Category.EVENTS,
            is_published=True,
        )

        self.assertContains(self.client.get(reverse("site:events")), "Evento publicado")
        self.assertContains(
            self.client.get(reverse("site:volunteer")),
            "Convocatoria publicada",
        )
        self.assertContains(
            self.client.get(reverse("site:questions")),
            "Pregunta publicada",
        )

    def test_editor_can_manage_content_but_cannot_delete_it(self):
        user = get_user_model().objects.create_user(
            username="editor-test",
            password="only-a-test-password",
            is_staff=True,
        )
        user.groups.add(Group.objects.get(name="Editor institucional"))
        self.client.force_login(user)

        add_response = self.client.get(reverse("admin:content_event_add"))
        self.assertEqual(add_response.status_code, 200)

        event = Event.objects.create(
            name="Evento de permisos",
            description="Prueba.",
            event_date=timezone.now() + timedelta(days=1),
            location="Prueba",
        )
        delete_response = self.client.get(
            reverse("admin:content_event_delete", args=(event.pk,))
        )
        self.assertEqual(delete_response.status_code, 403)

    def test_editor_can_create_content_through_admin(self):
        user = get_user_model().objects.create_user(
            username="editor-create-test",
            password="only-a-test-password",
            is_staff=True,
        )
        user.groups.add(Group.objects.get(name="Editor institucional"))
        self.client.force_login(user)

        response = self.client.post(
            reverse("admin:content_event_add"),
            {
                "name": "Evento creado desde Admin",
                "description": "Contenido de prueba.",
                "event_date_0": "2030-01-02",
                "event_date_1": "12:30:00",
                "location": "Ubicación de prueba",
                "status": Event.Status.UPCOMING,
                "is_published": "",
                "_save": "Guardar",
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(Event.objects.filter(name="Evento creado desde Admin").exists())

    def test_staff_without_content_permissions_cannot_add_records(self):
        user = get_user_model().objects.create_user(
            username="staff-test",
            password="only-a-test-password",
            is_staff=True,
        )
        self.client.force_login(user)

        response = self.client.get(reverse("admin:content_event_add"))

        self.assertEqual(response.status_code, 403)

    def test_admin_requires_login_and_csrf_protection(self):
        login_url = reverse("admin:login")
        anonymous_client = Client(enforce_csrf_checks=True)
        response = anonymous_client.get(reverse("admin:content_event_add"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(login_url, response.url)

        anonymous_client.get(login_url)
        csrf_response = anonymous_client.post(
            login_url,
            {"username": "nobody", "password": "not-a-real-password"},
        )
        self.assertEqual(csrf_response.status_code, 403)

    def test_admin_login_error_does_not_disclose_unknown_users(self):
        user = get_user_model().objects.create_user(
            username="known-test-user",
            password="only-a-test-password",
            is_staff=True,
        )
        login_url = reverse("admin:login")
        unknown_response = self.client.post(
            login_url,
            {"username": "unknown-test-user", "password": "wrong-password"},
        )
        wrong_password_response = self.client.post(
            login_url,
            {"username": user.username, "password": "wrong-password"},
        )

        self.assertEqual(unknown_response.status_code, 200)
        self.assertEqual(wrong_password_response.status_code, 200)
        self.assertEqual(
            unknown_response.context["form"].errors,
            wrong_password_response.context["form"].errors,
        )

    def test_security_headers_and_csp_are_present(self):
        response = self.client.get(reverse("site:home"))

        self.assertEqual(response.headers["X-Frame-Options"], "DENY")
        self.assertEqual(response.headers["X-Content-Type-Options"], "nosniff")
        self.assertEqual(response.headers["Referrer-Policy"], "strict-origin-when-cross-origin")
        self.assertIn("script-src 'self'", response.headers["Content-Security-Policy"])
        self.assertNotIn("unsafe-inline", response.headers["Content-Security-Policy"])

    def test_search_query_is_length_limited_and_autoescaped(self):
        query = "<script>alert(1)</script>" + ("x" * 200)

        response = self.client.get(reverse("site:search"), {"q": query})

        self.assertEqual(len(response.context["search_query"]), 120)
        self.assertNotContains(response, "<script>alert(1)</script>")
