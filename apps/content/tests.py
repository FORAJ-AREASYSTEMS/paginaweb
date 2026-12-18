from datetime import timedelta
from io import BytesIO
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from django.forms import modelform_factory
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from axes.models import AccessAttempt

from .models import (
    Event,
    FrequentlyAskedQuestion,
    InstitutionalContent,
    TeamMember,
    VolunteerOpportunity,
    VolunteerResource,
)
from .validators import (
    MAX_EVENT_IMAGE_BYTES,
    MAX_VOLUNTEER_PDF_BYTES,
    validate_event_image,
    validate_https_url,
    validate_volunteer_pdf,
    volunteer_pdf_extension_validator,
)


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

        resource = VolunteerResource.objects.create(
            slug="manual-test",
            title="Manual de prueba",
            resource_type=VolunteerResource.Type.MANUAL,
            external_url="https://example.org/manual",
        )
        self.assertEqual(VolunteerResource.objects.get(pk=resource.pk), resource)
        member = TeamMember.objects.create(
            name="Integrante de prueba",
            role="Cargo de prueba",
            quote="Contexto ficticio.",
            photo_path="brand/foraj/team/integrante-test.png",
            instagram_handle="integrante_test",
            display_order=1,
        )
        self.assertEqual(TeamMember.objects.get(pk=member.pk), member)

        event.delete()
        opportunity.delete()
        question.delete()
        content.delete()
        resource.delete()
        member.delete()
        self.assertFalse(Event.objects.exists())
        self.assertFalse(VolunteerOpportunity.objects.exists())
        self.assertFalse(FrequentlyAskedQuestion.objects.exists())
        self.assertFalse(
            InstitutionalContent.objects.filter(title="Contenido de prueba").exists()
        )
        self.assertFalse(VolunteerResource.objects.filter(slug="manual-test").exists())
        self.assertFalse(TeamMember.objects.filter(name="Integrante de prueba").exists())

    def test_volunteer_pdf_validator_checks_signature_extension_and_size(self):
        valid_pdf = SimpleUploadedFile(
            "manual.pdf",
            b"%PDF-1.7\nexample",
            content_type="application/pdf",
        )
        validate_volunteer_pdf(valid_pdf)

        invalid_pdf = SimpleUploadedFile(
            "manual.pdf",
            b"not a PDF",
            content_type="application/pdf",
        )
        with self.assertRaises(ValidationError):
            validate_volunteer_pdf(invalid_pdf)

        wrong_extension = SimpleUploadedFile(
            "manual.txt",
            b"%PDF-1.7\nexample",
            content_type="application/pdf",
        )
        with self.assertRaises(ValidationError):
            volunteer_pdf_extension_validator(wrong_extension)

        oversized_pdf = SimpleUploadedFile(
            "manual.pdf",
            b"%PDF-" + b"x" * MAX_VOLUNTEER_PDF_BYTES,
            content_type="application/pdf",
        )
        with self.assertRaises(ValidationError):
            validate_volunteer_pdf(oversized_pdf)

    def test_external_resource_urls_reject_credentials_and_invalid_ports(self):
        for value in (
            "https://trusted.example@attacker.example/file",
            "https://example.org:invalid/file",
            "http://example.org/file",
        ):
            with self.subTest(value=value):
                with self.assertRaises(ValidationError):
                    validate_https_url(value)

        validate_https_url("https://example.org/file")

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
        self.assertIn("add_teammember", editor_codenames)
        self.assertNotIn("delete_event", editor_codenames)
        self.assertNotIn("delete_teammember", editor_codenames)
        self.assertIn("delete_teammember", administrator_codenames)
        self.assertIn("add_debatetopic", editor_codenames)
        self.assertNotIn("change_debatepost", editor_codenames)
        self.assertEqual(
            moderator_codenames,
            {
                "view_frequentlyaskedquestion",
                "view_debatetopic",
                "view_debatepost",
                "change_debatepost",
                "view_debatereport",
                "change_debatereport",
            },
        )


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

    def test_published_team_profiles_render_with_their_instagram_accounts(self):
        response = self.client.get(reverse("site:about"))
        team_members = TeamMember.objects.filter(is_published=True)

        self.assertEqual(team_members.count(), 7)
        self.assertContains(response, "Equipo directivo")
        for member in team_members:
            with self.subTest(member=member.instagram_handle):
                self.assertContains(response, member.name)
                self.assertContains(response, member.role)
                self.assertContains(response, f"@{member.instagram_handle}")
                self.assertContains(response, member.photo_path)

        self.assertContains(response, "Te esperamos en alguna de estas comisiones")
        self.assertContains(response, "https://www.instagram.com/foraj.ok/")

    def test_official_manual_content_is_published_and_vision_remains_unconfirmed(self):
        response = self.client.get(reverse("site:about"))

        self.assertContains(response, "Historia")
        self.assertContains(response, "Promover la participación ciudadana")
        self.assertContains(response, "Objetivo general")
        self.assertContains(response, "Ejes estratégicos")
        self.assertContains(response, "Empoderamiento juvenil entre pares")
        self.assertContains(
            response,
            "La visión institucional queda pendiente de confirmación oficial.",
        )
        mission = InstitutionalContent.objects.get(category="mission")
        objective = InstitutionalContent.objects.get(category="objective")
        self.assertTrue(
            mission.description.startswith("Organizar espacios de debate")
        )
        self.assertTrue(
            objective.description.startswith("Promover la participación ciudadana")
        )
        self.assertEqual(
            InstitutionalContent.objects.filter(
                publication_status=InstitutionalContent.PublicationStatus.PUBLISHED,
            ).count(),
            5,
        )

    def test_unpublished_team_profiles_are_not_public(self):
        TeamMember.objects.create(
            name="Perfil pendiente",
            role="Cargo pendiente",
            quote="Texto de prueba.",
            photo_path="brand/foraj/team/pendiente.png",
            instagram_handle="perfil_pendiente",
        )

        response = self.client.get(reverse("site:about"))

        self.assertNotContains(response, "Perfil pendiente")
        self.assertNotContains(response, "@perfil_pendiente")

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
        resource_add_response = self.client.get(
            reverse("admin:content_volunteerresource_add")
        )
        self.assertEqual(resource_add_response.status_code, 200)
        team_member_add_response = self.client.get(
            reverse("admin:content_teammember_add")
        )
        self.assertEqual(team_member_add_response.status_code, 200)
        resource = VolunteerResource.objects.get(slug="volunteer-manual")
        resource_change_response = self.client.get(
            reverse("admin:content_volunteerresource_change", args=(resource.pk,))
        )
        self.assertEqual(resource_change_response.status_code, 200)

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

    def test_published_volunteer_resources_render_on_page(self):
        manual = VolunteerResource.objects.get(slug="volunteer-manual")
        self.assertEqual(
            manual.file.name,
            "private/volunteer_resources/manual-de-foraj.pdf",
        )
        with self.assertRaises(ValueError):
            manual.file.url
        response = self.client.get(reverse("site:volunteer"))

        self.assertContains(response, "Formulario oficial de inscripción")
        self.assertContains(response, "https://forms.gle/n59V5xCvTci3gRY6A")
        self.assertContains(response, "Descargar Manual de voluntarios (PDF)")
        self.assertContains(response, "Abrir carpeta del manual")
        self.assertContains(
            response,
            reverse("site:volunteer_resource_file", args=(manual.slug,)),
        )

    def test_published_manual_download_is_an_attachment(self):
        manual = VolunteerResource.objects.get(slug="volunteer-manual")
        with patch(
            "apps.content.storage.PrivateVolunteerStorage.open",
            return_value=BytesIO(b"%PDF-1.7\napproved manual"),
        ):
            response = self.client.get(
                reverse("site:volunteer_resource_file", args=(manual.slug,))
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/pdf")
        self.assertIn("attachment;", response["Content-Disposition"])
        self.assertEqual(
            b"".join(response.streaming_content),
            b"%PDF-1.7\napproved manual",
        )

    def test_draft_manual_is_not_publicly_downloadable(self):
        manual = VolunteerResource.objects.get(slug="volunteer-manual")
        manual.publication_status = VolunteerResource.PublicationStatus.DRAFT
        manual.save()

        self.assertEqual(
            self.client.get(
                reverse("site:volunteer_resource_file", args=(manual.slug,))
            ).status_code,
            404,
        )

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

        team_response = self.client.post(
            reverse("admin:content_teammember_add"),
            {
                "name": "Perfil creado por editor",
                "nickname": "",
                "role": "Coordinación de prueba",
                "quote": "Texto aprobado de prueba.",
                "photo_path": "brand/foraj/team/perfil-editor.png",
                "instagram_handle": "perfil_editor",
                "display_order": "8",
                "is_published": "",
                "_save": "Guardar",
            },
            follow=True,
        )
        self.assertEqual(team_response.status_code, 200)
        self.assertTrue(
            TeamMember.objects.filter(
                name="Perfil creado por editor",
                instagram_handle="perfil_editor",
            ).exists()
        )


class AdminLoginThrottlingTests(TestCase):
    def test_repeated_failed_admin_logins_are_temporarily_blocked(self):
        client = Client()
        responses = [
            client.post(
                "/admin/login/",
                {"username": "not-a-user", "password": "invalid-test-password"},
            )
            for _ in range(6)
        ]

        self.assertIn(429, [response.status_code for response in responses])
        attempt = AccessAttempt.objects.get(ip_address="127.0.0.1")
        self.assertNotIn("invalid-test-password", attempt.post_data)
        blocked_response = client.post(
            "/admin/login/",
            {"username": "not-a-user", "password": "invalid-test-password"},
        )
        self.assertEqual(blocked_response.status_code, 429)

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
