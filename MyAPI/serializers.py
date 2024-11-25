""" from rest_framework import serializers
from .models import GasLeakAlert

class GasLeakAlertSerializer(serializers.ModelSerializer):
    coordinates = serializers.SerializerMethodField()

    class Meta:
        model = GasLeakAlert
        fields = ['id', 'severity', 'coordinates',  'pressure']

    def get_coordinates(self, obj):
        return {'lat': obj.latitude, 'lng': obj.longitude} """
        
        
from rest_framework import serializers

class InfluxDataSerializer(serializers.Serializer):
    time = serializers.DateTimeField()
    sensor_id = serializers.CharField(max_length=255)
    location = serializers.CharField(max_length=255)
    temperature = serializers.FloatField(allow_null=True)
    pressure = serializers.FloatField(allow_null=True)
       