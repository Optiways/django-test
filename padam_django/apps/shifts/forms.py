from typing import Any

from django import forms
from django.core.exceptions import ValidationError

from padam_django.apps.shifts.models import BusShift
from padam_django.apps.shifts.validators import validate_stops


class BusShiftForm(forms.ModelForm):
    class Meta:
        model = BusShift
        fields = "__all__"

    def clean(self) -> dict[str, Any] | None:
        cleaned_data = super().clean()
        if not cleaned_data:
            return None
        stops = cleaned_data.get("stops")
        driver = cleaned_data.get("driver")
        bus = cleaned_data.get("bus")

        if stops and driver and bus:
            try:
                validate_stops(driver, bus, list(stops), exclude_pk=self.instance.pk)
            except ValidationError as e:
                raise forms.ValidationError(e.message)
            return cleaned_data
