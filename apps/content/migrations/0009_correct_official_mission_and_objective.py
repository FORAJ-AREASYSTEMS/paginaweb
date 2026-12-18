from django.db import migrations


OLD_MISSION = (
    "Promover la participación ciudadana, el intercambio cultural y el "
    "desarrollo de habilidades de oratoria y argumentación en jóvenes "
    "mediante actividades socioeducativas y debates interdisciplinarios "
    "locales y regionales."
)
NEW_MISSION = (
    "Organizar espacios de debate donde se incentiven las relaciones "
    "estudiantiles sanas, el intercambio entre escuelas y localidades, "
    "y la libre expresión en un marco organizado y de respeto mutuo."
)
OLD_OBJECTIVE = (
    "Organizar espacios de debate donde se incentiven las relaciones "
    "estudiantiles sanas, el intercambio entre escuelas y localidades, "
    "y la libre expresión en un marco organizado y de respeto mutuo."
)
NEW_OBJECTIVE = (
    "Promover la participación ciudadana, el intercambio cultural y el "
    "desarrollo de habilidades de oratoria y argumentación en jóvenes "
    "mediante actividades socioeducativas y debates interdisciplinarios "
    "locales y regionales."
)


def _replace_description(apps, title, category, old_description, new_description):
    InstitutionalContent = apps.get_model("content", "InstitutionalContent")
    records = InstitutionalContent.objects.filter(
        title=title,
        category=category,
        description=old_description,
    )
    for record in records.iterator():
        record.description = new_description
        record.save(update_fields=("description", "updated_at"))


def correct_official_content(apps, schema_editor):
    _replace_description(
        apps, "Misión", "mission", OLD_MISSION, NEW_MISSION
    )
    _replace_description(
        apps, "Objetivo general", "objective", OLD_OBJECTIVE, NEW_OBJECTIVE
    )


def reverse_official_content(apps, schema_editor):
    _replace_description(
        apps, "Misión", "mission", NEW_MISSION, OLD_MISSION
    )
    _replace_description(
        apps, "Objetivo general", "objective", NEW_OBJECTIVE, OLD_OBJECTIVE
    )


class Migration(migrations.Migration):

    dependencies = [
        ("content", "0008_seed_official_institutional_content"),
    ]

    operations = [
        migrations.RunPython(correct_official_content, reverse_official_content),
    ]
