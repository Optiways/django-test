from django.core.validators import ValidationError
from django.db import models


class Driver(models.Model):
    user = models.OneToOneField('users.User', on_delete=models.CASCADE, related_name='driver')

    def __str__(self):
        return f"Driver: {self.user.username} (id: {self.pk})"


class Bus(models.Model):
    licence_plate = models.CharField("Name of the bus", max_length=10)

    class Meta:
        verbose_name_plural = "Buses"

    def __str__(self):
        return f"Bus: {self.licence_plate} (id: {self.pk})"

class BusShift(models.Model): 
    bus = models.ForeignKey(Bus,on_delete=models.CASCADE,related_name="shifts") 
    driver = models.ForeignKey(Driver,on_delete=models.CASCADE,related_name="shifts") 
    bus_stop = models.ManyToManyField("geography.BusStop") 
    departure_time = models.DateTimeField() 
    arrival_time = models.DateTimeField() 
    
    class Meta: 
        verbose_name_plural = "Buses shifts"
        
    def __str__(self): 
        return f"BusShift: {self.bus.licence_plate}, Driver: {self.driver.user.username} (id: {self.pk})"
    
    def clean(self):
        """Validate the rules before saving """
        
        errors = {}
        
        # Departure time must be before arrival
        if self.departure_time >= self.arrival_time:
            errors['departure_time'] = "Departure time must be before arrival time."
        
        # Check overlapping for bus shifts
        bus_overlap = BusShift.objects.filter(
            bus=self.bus,
            departure_time__lt=self.arrival_time,
            arrival_time__gt=self.departure_time
        ).exclude(pk=self.pk)
        
        # Check overlapping for driver shifts
        driver_overlap  = BusShift.objects.filter(
            driver=self.driver,
            departure_time__lt=self.arrival_time,
            arrival_time__gt=self.departure_time
        ).exclude(pk=self.pk)
        
        
        if bus_overlap.exists():
            errors["bus"] = "This bus already has a shift in this time interval."
        
        if driver_overlap.exists():
            errors["driver"] = "This driver already has a shift in this time interval."
        
        if errors:
            raise ValidationError(errors)
        
    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)