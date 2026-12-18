from django.core.validators import MaxLengthValidator
from django.db import models
from django.db.models import Q
from django.utils import timezone


class DebateTopic(models.Model):
    class Category(models.TextChoices):
        INTERNATIONAL_RELATIONS = "international-relations", "Política y relaciones internacionales"
        ECONOMY = "economy", "Economía mundial"
        SCIENCE = "science", "Ciencia y tecnología"
        ENVIRONMENT = "environment", "Medioambiente y cambio climático"
        EDUCATION = "education", "Educación y juventud"
        HUMAN_RIGHTS = "human-rights", "Derechos humanos"
        INTERNATIONAL_ORGANIZATIONS = "organizations", "Organismos internacionales"
        CULTURE = "culture", "Cultura y sociedad"
        SECURITY = "security", "Conflictos y seguridad internacional"

    class Status(models.TextChoices):
        DRAFT = "draft", "Borrador"
        OPEN = "open", "Abierto"
        CLOSED = "closed", "Cerrado"

    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=180, unique=True)
    prompt = models.TextField(validators=[MaxLengthValidator(2_000)])
    category = models.CharField(max_length=24, choices=Category.choices)
    status = models.CharField(
        max_length=6,
        choices=Status.choices,
        default=Status.DRAFT,
    )
    created_at = models.DateTimeField(default=timezone.now)
    published_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ("-published_at", "title")
        indexes = [
            models.Index(
                fields=("status", "-published_at"),
                name="debate_topic_status_date",
            ),
        ]
        constraints = [
            models.CheckConstraint(
                condition=Q(
                    category__in=(
                        "international-relations",
                        "economy",
                        "science",
                        "environment",
                        "education",
                        "human-rights",
                        "organizations",
                        "culture",
                        "security",
                    )
                ),
                name="debate_topic_valid_category",
            ),
            models.CheckConstraint(
                condition=Q(status__in=("draft", "open", "closed")),
                name="debate_topic_valid_status",
            ),
        ]

    def __str__(self):
        return self.title


class DebatePost(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pendiente de moderación"
        PUBLISHED = "published", "Publicado"
        REJECTED = "rejected", "Rechazado"

    topic = models.ForeignKey(
        DebateTopic,
        on_delete=models.PROTECT,
        related_name="posts",
    )
    parent = models.ForeignKey(
        "self",
        on_delete=models.PROTECT,
        blank=True,
        null=True,
        related_name="replies",
    )
    author_alias = models.CharField(max_length=40)
    body = models.TextField(validators=[MaxLengthValidator(2_000)])
    status = models.CharField(
        max_length=9,
        choices=Status.choices,
        default=Status.PENDING,
    )
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("created_at",)
        indexes = [
            models.Index(
                fields=("topic", "status", "created_at"),
                name="debate_post_topic_status",
            ),
        ]
        constraints = [
            models.CheckConstraint(
                condition=Q(status__in=("pending", "published", "rejected")),
                name="debate_post_valid_status",
            ),
        ]

    def clean(self):
        super().clean()
        if self.parent_id and self.parent.topic_id != self.topic_id:
            from django.core.exceptions import ValidationError

            raise ValidationError(
                {"parent": "La respuesta debe pertenecer al mismo debate."}
            )
        if self.parent_id and self.parent.parent_id:
            from django.core.exceptions import ValidationError

            raise ValidationError(
                {"parent": "Solo se permite un nivel de respuestas."}
            )

    def __str__(self):
        return f"{self.author_alias} · {self.topic}"


class DebateReport(models.Model):
    class Reason(models.TextChoices):
        SPAM = "spam", "Spam o contenido fuera de tema"
        HARASSMENT = "harassment", "Insulto, acoso o discriminación"
        PERSONAL_DATA = "personal-data", "Información personal"
        MISINFORMATION = "misinformation", "Información dudosa o engañosa"
        OTHER = "other", "Otro motivo"

    class Status(models.TextChoices):
        OPEN = "open", "Pendiente"
        REVIEWED = "reviewed", "Revisado"
        DISMISSED = "dismissed", "Desestimado"

    post = models.ForeignKey(
        DebatePost,
        on_delete=models.PROTECT,
        related_name="reports",
    )
    reason = models.CharField(max_length=20, choices=Reason.choices)
    status = models.CharField(
        max_length=9,
        choices=Status.choices,
        default=Status.OPEN,
    )
    created_at = models.DateTimeField(default=timezone.now)
    reviewed_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ("status", "-created_at")
        indexes = [
            models.Index(
                fields=("status", "-created_at"),
                name="debate_report_status_date",
            ),
        ]
        constraints = [
            models.CheckConstraint(
                condition=Q(
                    reason__in=(
                        "spam",
                        "harassment",
                        "personal-data",
                        "misinformation",
                        "other",
                    )
                ),
                name="debate_report_valid_reason",
            ),
            models.CheckConstraint(
                condition=Q(status__in=("open", "reviewed", "dismissed")),
                name="debate_report_valid_status",
            ),
        ]

    def __str__(self):
        return f"Reporte #{self.pk} · {self.get_reason_display()}"
