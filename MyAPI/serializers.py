from rest_framework import serializers
from .models import GasLeakAlert

class GasLeakAlertSerializer(serializers.ModelSerializer):
    coordinates = serializers.SerializerMethodField()

    class Meta:
        model = GasLeakAlert
        fields = ['id', 'severity', 'coordinates',  'pressure']

    def get_coordinates(self, obj):
        return {'lat': obj.latitude, 'lng': obj.longitude}