from django import forms
from django.core.exceptions import ValidationError
from . import models
from django.db import models as django_models

from  datetime import datetime

class BusShiftForm(forms.ModelForm):
    class Meta:
        model = models.BusShift
        fields = '__all__'

    def clean(self):
        cleaned_data = super().clean()
        try :
            passage_times = [
                datetime.strptime(value, "%H:%M:%S").time()
                for key, valueList in self.data.lists() if key.endswith('-passage_time') for value in valueList if value
            ]
        except ValueError as err:
            raise ValidationError(f"could not upsert shift time parse faileds with error: {err}.")
            
        if not passage_times or len(passage_times) < 2:
            raise ValidationError("The bus route should be initialized with at least 2 elements")
            
        start_date = min(passage_times)
        end_date = max(passage_times)
        
        critical_shifts = models.BusShift.objects.filter(
            django_models.Q(driver=cleaned_data['driver']) | django_models.Q(bus=cleaned_data['bus']),
        )

        for shift in critical_shifts :
            shift_start_date, shift_end_date = shift.get_range_date()
            if not(
                (shift_start_date < start_date and shift_end_date < start_date ) or 
                (end_date < shift_start_date and end_date < shift_end_date)
            ):
                raise ValidationError(f"could not upsert shift because it conflicts with shift {shift.pk}.")

        self.instance.start_date = start_date
        self.instance.end_date = end_date

        return cleaned_data