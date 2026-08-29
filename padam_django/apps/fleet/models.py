from django.db import models


class Driver(models.Model):
    """A member of staff qualified to drive a bus.

    The driver identity is carried by the related user, not duplicated here:
    a driver is a role a user holds, so deleting the user cascades to the
    driver. The reverse accessor is named ``driver``, which is what
    ``users.User.is_driver`` probes to decide whether a user holds the role.

    A user holds the role at most once — the relation is one-to-one, so the
    database refuses a second driver row for the same user.
    """

    user = models.OneToOneField('users.User', on_delete=models.CASCADE, related_name='driver')

    def __str__(self):
        return f"Driver: {self.user.username} (id: {self.pk})"


class Bus(models.Model):
    """A vehicle in the fleet, identified by its licence plate.

    The plate is **not** constrained to be unique at the database level, and no
    format is validated: two rows may carry the same plate. Treat the primary
    key, never the plate, as the vehicle's identity.
    """

    licence_plate = models.CharField("Name of the bus", max_length=10)

    class Meta:
        verbose_name_plural = "Buses"

    def __str__(self):
        return f"Bus: {self.licence_plate} (id: {self.pk})"
