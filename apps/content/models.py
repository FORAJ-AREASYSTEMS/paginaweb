from django.core.validators import (
    FileExtensionValidator,
    MaxLengthValidator,
    RegexValidator,
)
from django.db import models
from django.db.models import Q
from django.utils import timezone

from .storage import PrivateVolunteerStorage
from .validators import (
    event_image_extension_validator,
    validate_event_image,
    validate_https_url,
    validate_volunteer_pdf,
    volunteer_pdf_extension_validator,
)


class Event(models.Model):
    class Status(models.TextChoices):
        UPCOMING = "upcoming", "Próximo"
        FINISHED = "finished", "Finalizado"
        CANCELLED = "cancelled", "Cancelado"

    name = models.CharField(max_length=180)
    description = models.TextField(validators=[MaxLengthValidator(10_000)])
    event_date = models.DateTimeField()
    location = models.CharField(max_length=240)
    status = models.CharField(
        max_length=12,
        choices=Status.choices,
        default=Status.UPCOMING,
    )
    image = models.ImageField(
        upload_to="event_images/%Y/%m/",
        blank=True,
        validators=[event_image_extension_validator, validate_event_image],
    )
    is_published = models.BooleanField(default=False)

    class Meta:
        ordering = ("event_date", "name")
        indexes = [
            models.Index(
                fields=("is_published", "event_date"),
                name="content_event_pub_date",
            ),
        ]
        constraints = [
            models.CheckConstraint(
                condition=Q(status__in=("upcoming", "finished", "cancelled")),
                name="content_event_valid_status",
            ),
        ]

    def __str__(self):
        return self.name


class VolunteerOpportunity(models.Model):
    class RegistrationStatus(models.TextChoices):
        OPEN = "open", "Abierta"
        CLOSED = "closed", "Cerrada"

    name = models.CharField(max_length=180)
    description = models.TextField(validators=[MaxLengthValidator(10_000)])
    requirements = models.TextField(validators=[MaxLengthValidator(5_000)])
    registration_status = models.CharField(
        max_length=6,
        choices=RegistrationStatus.choices,
        default=RegistrationStatus.CLOSED,
    )
    published_at = models.DateTimeField(default=timezone.now)
    is_published = models.BooleanField(default=False)

    class Meta:
        ordering = ("-published_at", "name")
        indexes = [
            models.Index(
                fields=("is_published", "published_at"),
                name="content_vol_pub_date",
            ),
        ]
        constraints = [
            models.CheckConstraint(
                condition=Q(registration_status__in=("open", "closed")),
                name="content_vol_valid_status",
            ),
        ]

    def __str__(self):
        return self.name


class VolunteerResource(models.Model):
    class Type(models.TextChoices):
        MANUAL = "manual", "Manual"
        REGISTRATION = "registration", "Formulario de inscripción"

    class PublicationStatus(models.TextChoices):
        DRAFT = "draft", "Borrador"
        PUBLISHED = "published", "Publicado"

    slug = models.SlugField(max_length=80, unique=True)
    title = models.CharField(max_length=180)
    description = models.CharField(max_length=500, blank=True)
    resource_type = models.CharField(max_length=12, choices=Type.choices)
    external_url = models.URLField(blank=True, validators=[validate_https_url])
    file = models.FileField(
        upload_to="private/volunteer_resources/",
        blank=True,
        storage=PrivateVolunteerStorage(),
        validators=[volunteer_pdf_extension_validator, validate_volunteer_pdf],
    )
    publication_status = models.CharField(
        max_length=9,
        choices=PublicationStatus.choices,
        default=PublicationStatus.DRAFT,
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("resource_type", "title")
        constraints = [
            models.CheckConstraint(
                condition=Q(resource_type__in=("manual", "registration")),
                name="content_volres_valid_type",
            ),
            models.CheckConstraint(
                condition=Q(publication_status__in=("draft", "published")),
                name="content_volres_valid_status",
            ),
            models.CheckConstraint(
                condition=~Q(external_url="") | ~Q(file=""),
                name="content_volres_has_location",
            ),
        ]

    def __str__(self):
        return self.title


class FrequentlyAskedQuestion(models.Model):
    class Category(models.TextChoices):
        PARTICIPATION = "participation", "Participación"
        EVENTS = "events", "Eventos"
        VOLUNTEERING = "volunteering", "Voluntariado"
        OTHER = "other", "Otra consulta"

    question = models.CharField(max_length=500)
    answer = models.TextField(validators=[MaxLengthValidator(10_000)])
    category = models.CharField(max_length=16, choices=Category.choices)
    created_at = models.DateTimeField(auto_now_add=True)
    is_published = models.BooleanField(default=False)

    class Meta:
        ordering = ("category", "created_at")
        indexes = [
            models.Index(
                fields=("is_published", "category"),
                name="content_faq_pub_category",
            ),
        ]
        constraints = [
            models.CheckConstraint(
                condition=Q(
                    category__in=("participation", "events", "volunteering", "other")
                ),
                name="content_faq_valid_category",
            ),
        ]

    def __str__(self):
        return self.question


class InstitutionalContent(models.Model):
    class Category(models.TextChoices):
        HISTORY = "history", "Historia"
        MISSION = "mission", "Misión"
        OBJECTIVE = "objective", "Objetivo general"
        VISION = "vision", "Visión"
        VALUES = "values", "Valores"
        BOARD = "board", "Comisión directiva"
        MANUAL = "manual", "Manual"
        OTHER = "other", "Otro"

    class PublicationStatus(models.TextChoices):
        DRAFT = "draft", "Borrador"
        PUBLISHED = "published", "Publicado"

    title = models.CharField(max_length=180)
    description = models.TextField(validators=[MaxLengthValidator(20_000)])
    category = models.CharField(max_length=12, choices=Category.choices)
    publication_status = models.CharField(
        max_length=9,
        choices=PublicationStatus.choices,
        default=PublicationStatus.DRAFT,
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("category", "title")
        indexes = [
            models.Index(
                fields=("publication_status", "category"),
                name="content_inst_pub_category",
            ),
        ]
        constraints = [
            models.CheckConstraint(
                condition=Q(
                    category__in=(
                        "history",
                        "mission",
                        "objective",
                        "vision",
                        "values",
                        "board",
                        "manual",
                        "other",
                    )
                ),
                name="content_inst_valid_category",
            ),
            models.CheckConstraint(
                condition=Q(publication_status__in=("draft", "published")),
                name="content_inst_valid_status",
            ),
        ]

    def __str__(self):
        return self.title


class TeamMember(models.Model):
    name = models.CharField(max_length=120)
    nickname = models.CharField(max_length=50, blank=True)
    role = models.CharField(max_length=180)
    quote = models.TextField(validators=[MaxLengthValidator(4_000)])
    photo_path = models.CharField(max_length=180)
    instagram_handle = models.CharField(
        max_length=30,
        unique=True,
        validators=[
            RegexValidator(
                regex=r"^[A-Za-z0-9._]+$",
                message="Ingresá un nombre de usuario de Instagram válido.",
            ),
        ],
    )
    display_order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=False)

    class Meta:
        ordering = ("display_order", "name")

    def __str__(self):
        return self.name
