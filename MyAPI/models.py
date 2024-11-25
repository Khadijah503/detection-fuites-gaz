""" from django.db import models

class GasLeakAlert(models.Model):
    id = models.AutoField(primary_key=True)  # Identifiant unique
    severity = models.CharField(
        max_length=10,
        choices=[('high', 'High'), ('medium', 'Medium'), ('low', 'Low')]
    )  # Sévérité
    latitude = models.FloatField()  # Latitude de la localisation
    longitude = models.FloatField()  # Longitude de la localisation
    pressure = models.FloatField()  # Pression mesurée
    
    def __str__(self):
        return f"Alert {self.id}: Severity {self.severity}, Location ({self.latitude}, {self.longitude})"
 """
 
 # sensors/models.py

from django.db import models

class InfluxMeasurement(models.Model):
    sensor_id = models.CharField(max_length=100)
    location = models.CharField(max_length=100)
    time = models.DateTimeField()
    temperature = models.FloatField()
    pressure = models.FloatField()

    def __str__(self):
        return f"{self.sensor_id} at {self.time}"
