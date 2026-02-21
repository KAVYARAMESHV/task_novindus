from django.db import models
from django.core.exceptions import ValidationError


# Create your models here.

class Airport(models.Model):
    code = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.code
    

class AirportRoute(models.Model):
    source_Airport = models.ForeignKey(Airport, on_delete=models.CASCADE, related_name='outgoing_route')
    destination_airport = models.ForeignKey(Airport, on_delete=models.CASCADE, related_name='incoming_routre')

    POSITION_CHOICES = (
        ('left', 'left'),
        ('right', 'right'),
    )

    position = models.CharField(max_length=50, choices=POSITION_CHOICES)
    duration = models.IntegerField()

    def clean(self):
        if self.source_Airpot == self.destination_airport:
            raise ValidationError("Both cannot be same!")
        
    def __str__(self):
        return f"{self.source_Airport.code} -> {self.destination_airport.code}"