from django.db import migrations


TEAM_MEMBERS = (
    {
        "name": "Antonella Mariani",
        "nickname": "",
        "role": "Presidenta y Fundadora",
        "quote": (
            "Los modelos me cambiaron la vida, así que decidí proponerme a cambiar "
            "la vida de los demás jóvenes para que puedan expresarse ante el mundo "
            "y poder defender sus valores, sus ideas, y sus pensamientos. Con este "
            "equipo directivo puedo asegurar que FORAJ va a salir adelante con los "
            "mejores pilares."
        ),
        "instagram_handle": "antoo_mariani",
        "photo_path": "brand/foraj/team/antoo_mariani.png",
        "display_order": 1,
    },
    {
        "name": "Diego Naselli",
        "nickname": "",
        "role": "Secretario General y Cofundador",
        "quote": (
            "Cómo uno de los fundadores de FORAJ quiero hacer que todos nos "
            "relacionemos bien en un ambiente sano y que crezcamos como una "
            "familia, unida, sincera y llena de debates, los cuales refuerzan los "
            "vínculos que uno posee con sus compañeros y amigos o incluso hace que "
            "se conozcan personas nuevas, con intereses en común y formando nuevos "
            "vínculos, sumándole a fomentar a qué los jóvenes que tienden a "
            "quedarse callados tengan su voz propia la cuál va a ser escuchada con "
            "atención"
        ),
        "instagram_handle": "diego_naselli",
        "photo_path": "brand/foraj/team/diego_naselli.png",
        "display_order": 2,
    },
    {
        "name": "Tiziano Gioglio",
        "nickname": "",
        "role": "Director de Comité de Voluntarios",
        "quote": (
            "Decidí sumarme a FORAJ para desmentir el hecho de que los más jóvenes "
            "no tienen la potestad de hablar y liderar a grandes masas de personas, "
            "demostrando así que los jóvenes también podemos aportar a la charla "
            "\"de grandes\"."
        ),
        "instagram_handle": "tz.s_ig",
        "photo_path": "brand/foraj/team/tz.s_ig.png",
        "display_order": 3,
    },
    {
        "name": "Bautista Ferrer",
        "nickname": "Pehu",
        "role": "Director de Asuntos Creativos",
        "quote": (
            "Veo en FORAJ productos de lo mejor de cada uno de los voluntarios de "
            "la organización plasmados en proyectos. Siempre fue un ideal poder "
            "formar parte de un espacio en el que a través del prueba y error, "
            "se le proporcione una experiencia tan única como entretenida a "
            "personas con y sin historial de debate. Espero, personalmente y "
            "según el rol que se me ha atribuído, poder dar no solo buenos "
            "resultados, sino también (y fundamentalmente) un ambiente de trabajo "
            "cálido, interactivo y ameno.\n\n"
            "Y finalmente, espero poder ver florecer este grupo, hacerse "
            "progresivamente más grande y llegar a más chicos y chicas que "
            "necesitan encontrar una forma de superar sus miedos y conseguir sus "
            "logros, motivándolos a seguir creciendo."
        ),
        "instagram_handle": "bautistaferrer1",
        "photo_path": "brand/foraj/team/bautistaferrer1.png",
        "display_order": 4,
    },
    {
        "name": "Lourdes Langer",
        "nickname": "",
        "role": "Directora de Finanzas",
        "quote": (
            "Entré en FORAJ para poder seguir mi camino atreves de los modelos y "
            "actividades políticas, pero esta vez desde el otro lado. Llevando a "
            "los delegados hermosas propuestas para que vean que un modelo es "
            "mucho más que simple política. Somos nosotros los que tenemos la "
            "misión de crear más espacios de debate donde la voz joven sea la "
            "protagonista."
        ),
        "instagram_handle": "luu_langer",
        "photo_path": "brand/foraj/team/luu_langer.png",
        "display_order": 5,
    },
    {
        "name": "Julieta Campana",
        "nickname": "",
        "role": "Directora de Recursos Humanos",
        "quote": (
            "Me motiva formar parte de FORAJ porque creo que los jóvenes "
            "necesitamos ocupar espacios donde nuestra voz sea escuchada, donde "
            "podamos expresar nuestras ideas, debatir y construir opiniones "
            "propias, sin miedo a ser juzgados. Me gusta involucrarme en espacios "
            "que nos permitan participar activamente, cuestionar, proponer y ser "
            "parte del cambio. Quiero aportar mi compromiso y mis ideas, pero "
            "también aprender de otras personas y contribuir a que FORAJ sea un "
            "lugar donde todas las voces tengan un espacio y una oportunidad de "
            "hacerse escuchar."
        ),
        "instagram_handle": "juli_c4",
        "photo_path": "brand/foraj/team/juli_c4.png",
        "display_order": 6,
    },
    {
        "name": "Facundo Oulton",
        "nickname": "",
        "role": "Director de Prensa",
        "quote": (
            "Me gustaría crear con FORAJ experiencias con gente nueva y también "
            "afianzar mis vínculos con mis compañeros dentro de la organización. "
            "Espero que sea una oportunidad para crecer como personas y crear un "
            "espacio para que los jóvenes como nosotros se manifiesten sin filtros "
            "ni censuras de por medio."
        ),
        "instagram_handle": "facuoulton",
        "photo_path": "brand/foraj/team/facuoulton.png",
        "display_order": 7,
    },
)


def seed_team_members(apps, schema_editor):
    TeamMember = apps.get_model("content", "TeamMember")
    for member in TEAM_MEMBERS:
        TeamMember.objects.update_or_create(
            instagram_handle=member["instagram_handle"],
            defaults={**member, "is_published": True},
        )


def remove_seeded_team_members(apps, schema_editor):
    TeamMember = apps.get_model("content", "TeamMember")
    TeamMember.objects.filter(
        instagram_handle__in=[
            member["instagram_handle"] for member in TEAM_MEMBERS
        ]
    ).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("content", "0005_teammember"),
    ]

    operations = [
        migrations.RunPython(seed_team_members, remove_seeded_team_members),
    ]
