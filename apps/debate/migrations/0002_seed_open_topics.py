from django.db import migrations
from django.utils import timezone


STARTER_TOPICS = (
    {
        "title": "Juventud y decisiones internacionales",
        "slug": "juventud-decisiones-internacionales",
        "prompt": (
            "¿Qué mecanismos pueden garantizar que las voces jóvenes influyan "
            "de manera significativa en las decisiones internacionales?"
        ),
        "category": "education",
    },
    {
        "title": "Cooperación ante el cambio climático",
        "slug": "cooperacion-cambio-climatico",
        "prompt": (
            "¿Qué principios debería priorizar la cooperación internacional "
            "cuando el cambio climático afecta de manera desigual a las comunidades?"
        ),
        "category": "environment",
    },
)


def create_starter_topics(apps, schema_editor):
    DebateTopic = apps.get_model("debate", "DebateTopic")
    now = timezone.now()
    for topic in STARTER_TOPICS:
        DebateTopic.objects.get_or_create(
            slug=topic["slug"],
            defaults={
                **topic,
                "status": "open",
                "created_at": now,
                "published_at": now,
            },
        )


def remove_starter_topics(apps, schema_editor):
    DebateTopic = apps.get_model("debate", "DebateTopic")
    DebateTopic.objects.filter(
        slug__in=[topic["slug"] for topic in STARTER_TOPICS],
    ).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("debate", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(create_starter_topics, remove_starter_topics),
    ]
