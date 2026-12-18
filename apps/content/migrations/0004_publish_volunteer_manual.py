from django.db import migrations


def publish_volunteer_manual(apps, schema_editor):
    VolunteerResource = apps.get_model("content", "VolunteerResource")
    VolunteerResource.objects.filter(slug="volunteer-manual").update(
        description="Manual oficial de voluntariado de FORAJ.",
        publication_status="published",
    )


def unpublish_volunteer_manual(apps, schema_editor):
    VolunteerResource = apps.get_model("content", "VolunteerResource")
    VolunteerResource.objects.filter(slug="volunteer-manual").update(
        description="Material interno pendiente de revisión antes de su publicación.",
        publication_status="draft",
    )


class Migration(migrations.Migration):

    dependencies = [
        ("content", "0003_volunteerresource"),
    ]

    operations = [
        migrations.RunPython(
            publish_volunteer_manual,
            unpublish_volunteer_manual,
        ),
    ]
