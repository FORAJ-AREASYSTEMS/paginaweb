from django.db.models.signals import post_migrate
from django.dispatch import receiver


CONTENT_MODELS = (
    "event",
    "volunteeropportunity",
    "volunteerresource",
    "frequentlyaskedquestion",
    "institutionalcontent",
    "teammember",
)

DEBATE_MODELS = ("debatetopic", "debatepost", "debatereport")

ROLE_PERMISSIONS = {
    "Administrador": {
        "content": tuple(
            f"{action}_{model}"
            for model in CONTENT_MODELS
            for action in ("add", "change", "delete", "view")
        ),
        "debate": tuple(
            f"{action}_{model}"
            for model in DEBATE_MODELS
            for action in ("add", "change", "delete", "view")
        ),
    },
    "Editor institucional": {
        "content": tuple(
            f"{action}_{model}"
            for model in CONTENT_MODELS
            for action in ("add", "change", "view")
        ),
        "debate": ("add_debatetopic", "change_debatetopic", "view_debatetopic"),
    },
    "Moderador": {
        "content": ("view_frequentlyaskedquestion",),
        "debate": (
            "view_debatetopic",
            "view_debatepost",
            "change_debatepost",
            "view_debatereport",
            "change_debatereport",
        ),
    },
}


@receiver(post_migrate, dispatch_uid="apps.content.create_content_roles")
def create_content_roles(sender, **kwargs):
    if sender.label not in ("content", "debate"):
        return

    from django.contrib.auth.models import Group, Permission

    for role_name, permissions_by_app in ROLE_PERMISSIONS.items():
        group, _ = Group.objects.get_or_create(name=role_name)
        permission_query = None
        for app_label, permission_codenames in permissions_by_app.items():
            app_permissions = Permission.objects.filter(
                content_type__app_label=app_label,
                codename__in=permission_codenames,
            )
            permission_query = (
                app_permissions
                if permission_query is None
                else permission_query | app_permissions
            )
        permissions = permission_query or Permission.objects.none()
        group.permissions.set(permissions)
