
from django import forms
from django.utils import timezone

from .models import Car


class CarForm(forms.ModelForm):

    class Meta:
        model = Car
        fields = [
            'name',
            'model_year',
            'engine',
            'registration',
            'current_odometer',
            'image',
        ]

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

    def clean_name(self):
        name = self.cleaned_data['name'].strip()

        if len(name) < 2:
            raise forms.ValidationError(
                'Vehicle name must contain at least 2 characters.'
            )

        return name

    def clean_model_year(self):
        year = self.cleaned_data['model_year']
        current_year = timezone.now().year

        if year < 1900 or year > current_year + 1:
            raise forms.ValidationError(
                f'Enter a valid model year between 1900 and {current_year + 1}.'
            )

        return year

    def clean_engine(self):
        engine = self.cleaned_data['engine'].strip()

        if len(engine) < 2:
            raise forms.ValidationError(
                'Please enter a valid engine description.'
            )

        return engine

    def clean_registration(self):
        registration = self.cleaned_data['registration'].strip().upper()

        if len(registration) < 2:
            raise forms.ValidationError(
                'Registration number must contain at least 2 characters.'
            )

        if self.user:
            existing_cars = Car.objects.filter(
                owner=self.user,
                registration__iexact=registration
            )

            if self.instance.pk:
                existing_cars = existing_cars.exclude(
                    pk=self.instance.pk
                )

            if existing_cars.exists():
                raise forms.ValidationError(
                    'You already have a vehicle with this registration number.'
                )

        return registration

    def clean_current_odometer(self):
        current_odometer = self.cleaned_data['current_odometer']

        latest_record = self.instance.maintenance_records.order_by(
            '-service_date',
            '-id'
        ).first() if self.instance.pk else None

        if (
            latest_record
            and current_odometer < latest_record.odometer
        ):
            raise forms.ValidationError(
                f'Current mileage cannot be lower than the latest '
                f'maintenance reading ({latest_record.odometer:,} km).'
            )

        return current_odometer
