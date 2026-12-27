from django import forms
from django.utils import timezone

from .models import MaintenanceRecord


class MaintenanceRecordForm(forms.ModelForm):

    class Meta:
        model = MaintenanceRecord
        fields = [
            'service_type',
            'description',
            'service_date',
            'odometer',
            'cost',
            'workshop',
            'next_service_date',
            'next_service_mileage',
        ]

        widgets = {
            'service_date': forms.DateInput(
                attrs={'type': 'date'}
            ),
            'next_service_date': forms.DateInput(
                attrs={'type': 'date'}
            ),
            'description': forms.Textarea(
                attrs={'rows': 4}
            ),
        }

    def clean_service_date(self):
        service_date = self.cleaned_data['service_date']

        if service_date > timezone.localdate():
            raise forms.ValidationError(
                'Service date cannot be in the future.'
            )

        return service_date

    def clean(self):
        cleaned_data = super().clean()

        service_date = cleaned_data.get('service_date')
        next_service_date = cleaned_data.get('next_service_date')

        odometer = cleaned_data.get('odometer')
        next_service_mileage = cleaned_data.get(
            'next_service_mileage'
        )

        if (
            service_date
            and next_service_date
            and next_service_date < service_date
        ):
            self.add_error(
                'next_service_date',
                'Next service date cannot be before the current service date.'
            )

        if (
            odometer is not None
            and next_service_mileage is not None
            and next_service_mileage <= odometer
        ):
            self.add_error(
                'next_service_mileage',
                'Next service mileage must be greater than current mileage.'
            )

        return cleaned_data
