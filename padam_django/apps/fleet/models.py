from django.db import models
from django.core.exceptions import ValidationError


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

class BusStop(models.Model):
    # on_delete=models.CASCADE because for now, this is the only use 
    place = models.OneToOneField('geography.Place', on_delete=models.CASCADE, related_name='emplacement')
    name = models.CharField('Name of the stop', max_length=100)

    class Meta:
        verbose_name_plural = "Bus Stops"

    def __str__(self):
        return f"Stop: {self.name} on street {self.place.name} (id: {self.pk})"

class BusPassage(models.Model):
    bus_stop = models.ForeignKey(BusStop, on_delete=models.DO_NOTHING , related_name='bus_stop', blank=False)
    bus_shift = models.ForeignKey('BusShift', on_delete=models.CASCADE, blank=False)
    passage_time = models.TimeField(blank=False)
    

class BusShift(models.Model):
    bus = models.ForeignKey('fleet.Bus', on_delete=models.CASCADE, related_name='bus', blank=False)
    driver = models.ForeignKey('fleet.Driver', on_delete=models.CASCADE, related_name='driver', blank=False)
    bus_route = models.ManyToManyField(BusStop, through=BusPassage)
    start_date = models.TimeField(null=True, blank=True)
    end_date = models.TimeField(null=True, blank=True)
    
    class Meta:
        verbose_name_plural = "Bus Shifts"
    
    def __str__(self):
        res = f"Shift: {self.pk} / bus: {self.bus} / driver: {self.driver}"
        if not self.start_date is None and not self.end_date is None :
            res += f" (from {self.start_date} to {self.end_date})"
        return res

    def get_range_date(self):
        start_date, end_date = self.start_date, self.end_date

        bus_passages = BusPassage.objects.filter(bus_shift=self)
        if not bus_passages.exists():
            return start_date, end_date
        if start_date is None :
            start_date = bus_passages.order_by("passage_time").first().passage_time
        if end_date is None :
            end_date = bus_passages.order_by("-passage_time").first().passage_time
        return start_date, end_date

