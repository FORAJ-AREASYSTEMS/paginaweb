import json
from datetime import datetime, timezone as datetime_timezone
from io import BytesIO
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from django.core.cache import cache
from django.db.models.deletion import ProtectedError
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from .countries import flag_asset_path, get_countries, get_country
from .models import DebatePost, DebateReport, DebateTopic
from .news import NewsUnavailable, fetch_news


class CountryExplorerTests(TestCase):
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

    def test_dataset_contains_exactly_193_un_members_and_excludes_observers(self):
        countries = get_countries()
        codes = {country["code"] for country in countries}

        self.assertEqual(len(countries), 193)
        self.assertEqual(len(codes), 193)
        self.assertNotIn("VA", codes)
        self.assertNotIn("PS", codes)
        self.assertEqual(get_country("ar")["name_es"], "Argentina")
        self.assertEqual(flag_asset_path("AR"), "flags/ar.svg")
        self.assertEqual(flag_asset_path("ARG"), "")
        repository_root = Path(__file__).resolve().parents[2]
        self.assertTrue(
            all(
                (repository_root / "static" / flag_asset_path(code)).is_file()
                for code in codes
            )
        )

    def test_country_search_and_region_filter_are_applied(self):
        response = self.client.get(
            reverse("site:debate_countries"),
            {"q": "argentina", "region": "Americas"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Argentina")
        self.assertEqual(response.context["countries"][0]["code"], "AR")
        self.assertEqual(len(response.context["countries"]), 1)

    def test_country_profile_contains_facts_and_returns_404_for_observer(self):
        response = self.client.get(reverse("site:debate_country", args=("AR",)))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Buenos Aires")
        self.assertContains(response, "Brasil")
        self.assertContains(response, "Chile")
        self.assertContains(response, "Estado miembro de las Naciones Unidas")
        self.assertEqual(
            self.client.get(reverse("site:debate_country", args=("VA",))).status_code,
            404,
        )


class NewsServiceTests(TestCase):
    def setUp(self):
        cache.clear()

    def tearDown(self):
        cache.clear()

    def test_news_metadata_is_deduplicated_and_never_exposes_media_images(self):
        article = {
            "title": "Titular real de prueba",
            "url": "https://news.example.org/story",
            "seendate": "20261218T130000Z",
            "socialimage": "https://news.example.org/photo.jpg",
            "domain": "spoofed-source.example",
            "language": "Spanish",
            "sourcecountry": "Argentina",
        }
        payload = {"articles": [article, article, {**article, "url": "http://insecure.example"}]}
        with patch(
            "apps.debate.news.urlopen",
            return_value=BytesIO(json.dumps(payload).encode("utf-8")),
        ) as open_url:
            result = fetch_news()
            cached_result = fetch_news()

        self.assertEqual(open_url.call_count, 1)
        self.assertEqual(len(result["articles"]), 1)
        normalized = result["articles"][0]
        self.assertEqual(normalized["source_country_code"], "AR")
        self.assertEqual(normalized["domain"], "news.example.org")
        self.assertNotIn("socialimage", normalized)
        self.assertNotIn("summary", normalized)
        self.assertEqual(cached_result, result)

    def test_service_errors_are_not_returned_as_empty_success(self):
        with patch(
            "apps.debate.news.urlopen",
            side_effect=URLError("unavailable"),
        ) as open_url:
            with self.assertRaises(NewsUnavailable):
                fetch_news("economy")
            with self.assertRaises(NewsUnavailable):
                fetch_news("science")

        self.assertEqual(open_url.call_count, 1)

    def test_rate_limit_serves_last_successful_results(self):
        article = {
            "title": "Titular guardado",
            "url": "https://news.example.org/story",
            "seendate": "20261218T130000Z",
            "domain": "news.example.org",
        }
        payload = {"articles": [article]}
        with patch(
            "apps.debate.news.urlopen",
            return_value=BytesIO(json.dumps(payload).encode("utf-8")),
        ):
            fresh_result = fetch_news()
        cache.delete("debate_news:all")

        rate_limit = HTTPError(
            "https://api.gdeltproject.org/api/v2/doc/doc",
            429,
            "Too Many Requests",
            {"Retry-After": "900"},
            None,
        )
        with patch("apps.debate.news.urlopen", side_effect=rate_limit):
            stale_result = fetch_news()

        self.assertFalse(fresh_result["is_stale"])
        self.assertTrue(stale_result["is_stale"])
        self.assertEqual(stale_result["articles"], fresh_result["articles"])
        self.assertTrue(cache.get("debate_news_unavailable"))

    def test_article_links_with_credentials_are_discarded(self):
        payload = {
            "articles": [
                {
                    "title": "Titular real de prueba",
                    "url": "https://trusted.example@attacker.example/story",
                    "seendate": "20261218T130000Z",
                    "domain": "trusted.example",
                },
            ],
        }
        with patch(
            "apps.debate.news.urlopen",
            return_value=BytesIO(json.dumps(payload).encode("utf-8")),
        ):
            result = fetch_news()

        self.assertEqual(result["articles"], [])


class DebateParticipationTests(TestCase):
    def setUp(self):
        self.topic = DebateTopic.objects.get(
            slug="juventud-decisiones-internacionales",
        )
        self.topic_url = reverse("site:debate_topic", args=(self.topic.slug,))

    def test_contributions_are_pending_until_moderated(self):
        response = self.client.post(
            self.topic_url,
            {"author_alias": "Voz joven", "body": "Propongo abrir más espacios."},
        )

        self.assertRedirects(response, self.topic_url)
        post = DebatePost.objects.get()
        self.assertEqual(post.status, DebatePost.Status.PENDING)
        self.assertNotContains(self.client.get(self.topic_url), "Propongo abrir más espacios.")

        post.status = DebatePost.Status.PUBLISHED
        post.save()
        self.assertContains(self.client.get(self.topic_url), "Propongo abrir más espacios.")

    def test_submission_requires_csrf_and_limits_payload_length(self):
        csrf_client = Client(enforce_csrf_checks=True)
        response = csrf_client.post(
            self.topic_url,
            {"author_alias": "Voz", "body": "Un aporte breve."},
        )
        self.assertEqual(response.status_code, 403)

        form_response = self.client.post(
            self.topic_url,
            {"author_alias": "Voz", "body": "x" * 2_001},
        )
        self.assertEqual(form_response.status_code, 400)
        self.assertFalse(DebatePost.objects.exists())

    def test_public_contributions_are_rate_limited_per_session(self):
        self.client.get(self.topic_url)
        session = self.client.session
        session["debate_last_post_at"] = timezone.now().timestamp()
        session.save()

        response = self.client.post(
            self.topic_url,
            {"author_alias": "Voz", "body": "Un aporte breve."},
        )

        self.assertEqual(response.status_code, 429)
        self.assertFalse(DebatePost.objects.exists())
        self.assertContains(response, "Esperá unos segundos", status_code=429)

    def test_invalid_reply_shows_errors_in_the_reply_form(self):
        root = DebatePost.objects.create(
            topic=self.topic,
            author_alias="Participante",
            body="Aporte inicial.",
            status=DebatePost.Status.PUBLISHED,
        )

        response = self.client.post(
            self.topic_url,
            {
                "reply-author_alias": "Respuesta",
                "reply-body": "x" * 2_001,
                "parent": str(root.pk),
            },
        )

        self.assertEqual(response.status_code, 400)
        self.assertContains(response, "2000 caracteres", status_code=400)
        self.assertFalse(DebatePost.objects.filter(author_alias="Respuesta").exists())

    def test_replies_must_reference_a_published_root_post(self):
        root = DebatePost.objects.create(
            topic=self.topic,
            author_alias="Participante",
            body="Aporte inicial.",
            status=DebatePost.Status.PUBLISHED,
        )
        response = self.client.post(
            self.topic_url,
            {
                "reply-author_alias": "Respuesta",
                "reply-body": "Respuesta de prueba.",
                "parent": str(root.pk),
            },
        )

        self.assertRedirects(response, self.topic_url)
        reply = DebatePost.objects.get(author_alias="Respuesta")
        self.assertEqual(reply.parent_id, root.pk)
        self.assertEqual(reply.status, DebatePost.Status.PENDING)

    def test_public_reports_only_record_reason_and_no_reporter_identity(self):
        post = DebatePost.objects.create(
            topic=self.topic,
            author_alias="Participante",
            body="Aporte reportable.",
            status=DebatePost.Status.PUBLISHED,
        )
        response = self.client.post(
            reverse("site:debate_report", args=(self.topic.slug,)),
            {"post": str(post.pk), "reason": DebateReport.Reason.HARASSMENT},
        )

        self.assertRedirects(response, self.topic_url)
        report = DebateReport.objects.get()
        self.assertEqual(report.post_id, post.pk)
        self.assertEqual(report.status, DebateReport.Status.OPEN)
        stored_fields = {field.name for field in report._meta.fields}
        self.assertFalse({"reporter_email", "reporter_ip", "reporter_name"} & stored_fields)

    def test_closed_topics_reject_new_public_contributions(self):
        self.topic.status = DebateTopic.Status.CLOSED
        self.topic.save()
        response = self.client.post(
            self.topic_url,
            {"author_alias": "Voz", "body": "No debería entrar."},
        )

        self.assertEqual(response.status_code, 403)
        self.assertFalse(DebatePost.objects.exists())

    def test_related_debate_records_are_protected_from_cascading_deletion(self):
        post = DebatePost.objects.create(
            topic=self.topic,
            author_alias="Participante",
            body="Aporte para comprobar retención.",
            status=DebatePost.Status.PUBLISHED,
        )
        reply = DebatePost.objects.create(
            topic=self.topic,
            parent=post,
            author_alias="Respuesta",
            body="Respuesta para comprobar retención.",
            status=DebatePost.Status.PUBLISHED,
        )
        DebateReport.objects.create(
            post=post,
            reason=DebateReport.Reason.OTHER,
        )
        DebateReport.objects.create(
            post=reply,
            reason=DebateReport.Reason.OTHER,
        )

        with self.assertRaises(ProtectedError):
            post.delete()
        with self.assertRaises(ProtectedError):
            reply.delete()
        with self.assertRaises(ProtectedError):
            self.topic.delete()


class NewsPageTests(TestCase):
    def setUp(self):
        self.articles = [
            {
                "title": "Titular desde Argentina",
                "url": "https://news.example.org/ar",
                "domain": "news.example.org",
                "source_country": "Argentina",
                "source_country_code": "AR",
                "published_at": datetime(2026, 12, 18, tzinfo=datetime_timezone.utc),
            },
            {
                "title": "Titular desde Francia",
                "url": "https://news.example.org/fr",
                "domain": "news.example.org",
                "source_country": "France",
                "source_country_code": "FR",
                "published_at": datetime(2026, 12, 18, tzinfo=datetime_timezone.utc),
            },
        ]

    @patch("apps.debate.views.fetch_news")
    def test_news_filters_by_source_country_and_explains_metadata_only(self, fetch):
        fetch.return_value = {
            "articles": self.articles,
            "updated_at": timezone.now(),
            "topic": "all",
        }
        response = self.client.get(
            reverse("site:debate_news"),
            {"country": "AR", "topic": "all"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Titular desde Argentina")
        self.assertNotContains(response, "Titular desde Francia")
        self.assertContains(response, "no necesariamente al lugar del hecho")

    @patch("apps.debate.views.fetch_news")
    def test_news_page_identifies_cached_articles_as_stale(self, fetch):
        fetch.return_value = {
            "articles": self.articles[:1],
            "updated_at": timezone.now(),
            "topic": "all",
            "is_stale": True,
        }

        response = self.client.get(reverse("site:debate_news"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Última actualización exitosa")
        self.assertContains(response, "no noticias en tiempo real")
        self.assertContains(response, "Titular desde Argentina")
