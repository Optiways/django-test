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
    bus_stops = models.ManyToManyField("geography.BusStop") 
    
    class Meta: 
        verbose_name_plural = "Buses shifts"
        
    
    @property
    def departure_at(self):
        first_stop = self.bus_stops.first()
        return first_stop.arrival_at if first_stop else None
    
    @property
    def arrival_at(self):
        last_stop = self.bus_stops.last()
        return last_stop.arrival_at if last_stop else None
    
    def __str__(self): 
        return f"BusShift: {self.bus.licence_plate}, Driver: {self.driver.user.username} (id: {self.pk})"