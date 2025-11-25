from django import forms
from .models import BusShift

class BusShiftForm(forms.ModelForm):
    class Meta:
        model = BusShift
        fields = "__all__"

    def clean_bus_stop(self):
        bus_stops = self.cleaned_data["bus_stop"]

        if len(bus_stops) < 2:
            raise forms.ValidationError(
                "A shift must have at least 2 bus stops."
            )

        return bus_stops