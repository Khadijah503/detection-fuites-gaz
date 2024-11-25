from django.urls import path, include
from . import views
from rest_framework import routers

#router = routers.DefaultRouter()
#router.register('MyAPI', views.gasleakView) 
urlpatterns = [
	
  
    #('detect-leak/', views.leak, name='detect-leak'),
    path('influxdb/', views.InfluxDataView.as_view(), name='influxdb-data'),
  
 
] 
