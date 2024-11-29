from rest_framework import serializers

class InfluxDataSerializer(serializers.Serializer):
    time = serializers.DateTimeField()
    section = serializers.CharField(max_length=255)
    location = serializers.CharField(max_length=255)
    pressure_predicted = serializers.FloatField(allow_null=True)
    pressure = serializers.FloatField(allow_null=True)
       