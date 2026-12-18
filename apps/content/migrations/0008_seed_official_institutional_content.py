from django.db import migrations


INSTITUTIONAL_CONTENT = (
    {
        "title": "Historia",
        "category": "history",
        "description": (
            "FORAJ nació de la preocupación por la baja participación ciudadana "
            "de muchos jóvenes y por la falta de espacios donde expresarse y "
            "debatir sin presión social. Desde la juventud se impulsó una "
            "organización para crear esos espacios y fortalecer la oratoria y la "
            "argumentación. Como resume el Manual oficial: “FORAJ nació en una "
            "escuela, nació en la sociedad actual, por chicos que detectaron un "
            "problema y decidieron tomar acción”."
        ),
    },
    {
        "title": "Misión",
        "category": "mission",
        "description": (
            "Promover la participación ciudadana, el intercambio cultural y el "
            "desarrollo de habilidades de oratoria y argumentación en jóvenes "
            "mediante actividades socioeducativas y debates interdisciplinarios "
            "locales y regionales."
        ),
    },
    {
        "title": "Objetivo general",
        "category": "objective",
        "description": (
            "Organizar espacios de debate donde se incentiven las relaciones "
            "estudiantiles sanas, el intercambio entre escuelas y localidades, "
            "y la libre expresión en un marco organizado y de respeto mutuo."
        ),
    },
    {
        "title": "Valores",
        "category": "values",
        "description": (
            "Responsabilidad individual y colectiva\n"
            "Diversidad de pensamiento\n"
            "Democracia\n"
            "Integridad, respeto y empatía\n"
            "Empoderamiento juvenil entre pares"
        ),
    },
    {
        "title": "Ejes estratégicos",
        "category": "other",
        "description": (
            "Participación ciudadana: incentivar el compromiso civil y el "
            "análisis de problemáticas locales y globales mediante simulaciones "
            "de órganos de deliberación.\n\n"
            "Oratoria y argumentación: brindar herramientas prácticas de "
            "oratoria, negociación y resolución pacífica de conflictos a "
            "estudiantes del ciclo orientado de secundaria.\n\n"
            "Intercambio cultural e institucional: generar encuentros entre "
            "delegaciones de distintas escuelas, localidades e instituciones "
            "educativas."
        ),
    },
)


def seed_institutional_content(apps, schema_editor):
    InstitutionalContent = apps.get_model("content", "InstitutionalContent")
    for item in INSTITUTIONAL_CONTENT:
        InstitutionalContent.objects.get_or_create(
            title=item["title"],
            category=item["category"],
            defaults={
                "description": item["description"],
                "publication_status": "published",
            },
        )


class Migration(migrations.Migration):

    dependencies = [
        ("content", "0007_remove_institutionalcontent_content_inst_valid_category_and_more"),
    ]

    operations = [
        migrations.RunPython(seed_institutional_content, migrations.RunPython.noop),
    ]
