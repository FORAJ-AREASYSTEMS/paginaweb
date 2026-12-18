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

ROLE_PERMISSIONS = {
    "Administrador": tuple(
        f"{action}_{model}"
        for model in CONTENT_MODELS
        for action in ("add", "change", "delete", "view")
    ),
    "Editor institucional": tuple(
        f"{action}_{model}"
        for model in CONTENT_MODELS
        for action in ("add", "change", "view")
    ),
    "Moderador": ("view_frequentlyaskedquestion",),
}


@receiver(post_migrate, dispatch_uid="apps.content.create_content_roles")
def create_content_roles(sender, **kwargs):
    if sender.label != "content":
        return

    from django.contrib.auth.models import Group, Permission

    for role_name, permission_codenames in ROLE_PERMISSIONS.items():
        group, _ = Group.objects.get_or_create(name=role_name)
        permissions = Permission.objects.filter(
            content_type__app_label="content",
            codename__in=permission_codenames,
        )
        group.permissions.set(permissions)
