from django.urls import path, include
from . import views

urlpatterns = [


    #('detect-leak/', views.leak, name='detect-leak'),
    path('influxdb/', views.InfluxDataView.as_view(), name='influxdb-data'),
    path('capteur_data/<str:capteur>/', views.SensorSpecificView.as_view(), name='sensor-specific'),

]
