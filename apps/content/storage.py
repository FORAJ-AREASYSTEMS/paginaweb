from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.utils.deconstruct import deconstructible


@deconstructible
class PrivateVolunteerStorage(FileSystemStorage):
    def __init__(self):
        super().__init__(location=settings.BASE_DIR / "private_media")

    def url(self, name):
        raise ValueError("Los archivos privados de voluntariado no tienen URL pública.")
