from django.conf import settings
from django.core.validators import MinValueValidator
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

    current_odometer = models.PositiveIntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        help_text='Current vehicle mileage in kilometres.'
    )

    image = models.ImageField(
        upload_to='cars/',
        blank=True,
        null=True
    )

    def __str__(self):
        return self.name


class MaintenanceRecord(models.Model):

    class ServiceType(models.TextChoices):
        OIL_CHANGE = 'oil_change', 'Oil Change'
        FILTER_REPLACEMENT = 'filter_replacement', 'Filter Replacement'
        TYRE_SERVICE = 'tyre_service', 'Tyre Service'
        BRAKE_SERVICE = 'brake_service', 'Brake Service'
        ENGINE_REPAIR = 'engine_repair', 'Engine Repair'
        BATTERY = 'battery', 'Battery'
        GENERAL_SERVICE = 'general_service', 'General Service'
        OTHER = 'other', 'Other'

    car = models.ForeignKey(
        Car,
        on_delete=models.CASCADE,
        related_name='maintenance_records'
    )

    service_type = models.CharField(
        max_length=30,
        choices=ServiceType.choices
    )

    description = models.TextField()

    service_date = models.DateField()

    odometer = models.PositiveIntegerField(
        validators=[MinValueValidator(0)],
        help_text='Vehicle mileage in kilometres.'
    )

    cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text='Maintenance cost in PKR.'
    )

    workshop = models.CharField(
        max_length=150,
        blank=True
    )

    next_service_date = models.DateField(
        null=True,
        blank=True
    )

    next_service_mileage = models.PositiveIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0)]
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-service_date', '-id']

    def __str__(self):
        return f'{self.car.name} - {self.get_service_type_display()}'

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        # Automatically update the car's odometer when
        # a maintenance record has a higher mileage.
        Car.objects.filter(
            pk=self.car_id,
            current_odometer__lt=self.odometer
        ).update(
            current_odometer=self.odometer
        )