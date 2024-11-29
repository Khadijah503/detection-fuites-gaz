from django.db import models

class InfluxMeasurement(models.Model):
    capteur = models.CharField(max_length=100)
    time = models.DateTimeField()
    pressure_predicted = models.FloatField()
    pressure = models.FloatField()

    def __str__(self):
        return f"{self.capteur} at {self.time}"
