from django.db import models
from django.utils import timezone
import string
import random


def generate_short_code():
    length = 6
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))


class ShortenedURL(models.Model):
    original_url = models.URLField()
    short_code = models.CharField(max_length=50, unique=True, default=generate_short_code)
    created_at = models.DateTimeField(auto_now_add=True)
    expiration = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.short_code} -> {self.original_url}"

    def is_expired(self):
        if not self.expiration:
            return False
        return timezone.now() > self.expiration