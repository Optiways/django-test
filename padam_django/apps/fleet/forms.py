from django import forms
from django.core.validators import ValidationError
from .models import BusShift

class BusShiftAdminForm(forms.ModelForm):
    class Meta:
        model = BusShift
        fields = "__all__"
    
    def clean(self):   
        cleaned_data = super().clean()
        bus = cleaned_data.get("bus")
        driver = cleaned_data.get("driver")
        bus_stops = cleaned_data.get("bus_stops")
        
        # Validate minimum number of stops 
        self._validate_bus_minimum_stops(bus_stops)
        
        # Get departure and arrival time of the bus shift
        departure_at, arrival_at=self._get_bus_shift_first_and_last_stop_time(bus_stops)
        
        # Departure time must be before arrival
        self._validate_shift_times(departure_at,arrival_at)
        
        # Validate no overlapping shifts
        self._validate_no_overlapping_shift(bus, driver, departure_at, arrival_at)
        
        return cleaned_data
    
    def _validate_bus_minimum_stops(self,bus_stops):
        if not bus_stops or bus_stops.count() < 2:
            raise ValidationError(
                "A shift must have at least 2 bus stops."
            )
            
    def _get_bus_shift_first_and_last_stop_time(self,bus_stops):
        departure_at = bus_stops.first().arrival_at
        arrival_at = bus_stops.last().arrival_at
        
        if not departure_at or not arrival_at:
            raise ValidationError("Invalid bus shift time")
        
        return departure_at, arrival_at
    
    def _validate_shift_times(self,departure_at,arrival_at):
        if departure_at >= arrival_at :
            raise ValidationError(
                "Departure time must be before arrival time."
            )
    
    def _validate_no_overlapping_shift(self, bus, driver, departure_at, arrival_at): 
        self._check_overlapping_shifts(bus,departure_at,arrival_at,"bus")
        self._check_overlapping_shifts(driver,departure_at,arrival_at,"driver")
        
    def _check_overlapping_shifts(self,entity,departure_at,arrival_at,entity_type):
        overlapping_shifts = BusShift.objects.filter(
            **{entity_type: entity}
        ).exclude(pk=self.instance.pk)
        
        for shift in overlapping_shifts:
            shift_arrival_time = shift.arrival_at
            shift_departure_time = shift.departure_at
            
            if shift_arrival_time and shift_departure_time:
                if shift_departure_time < arrival_at and shift_arrival_time > departure_at :
                    raise ValidationError(
                        f"This {entity_type} already has a shift in this time interval."
                    )    