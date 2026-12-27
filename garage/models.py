from django.conf import settings
from django.db import models


class Car(models.Model):

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='cars'
    )

    name = models.CharField(max_length=100)
    model_year = models.IntegerField()
    engine = models.CharField(max_length=50)
    registration = models.CharField(max_length=100)

    image = models.ImageField(
        upload_to='cars/',
        blank=True,
        null=True
    )

    def __str__(self):
        return self.name