from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.pagination import PageNumberPagination
from influxdb_client import InfluxDBClient
from .models import InfluxMeasurement

# Configuration InfluxDB
INFLUXDB_URL = "http://localhost:8086"
INFLUXDB_TOKEN = "your-super-secret-token"
INFLUXDB_ORG = "myorg"
INFLUXDB_BUCKET = "iot_data"

# Connexion InfluxDB
client = InfluxDBClient(url=INFLUXDB_URL, token=INFLUXDB_TOKEN, org=INFLUXDB_ORG)

class InfluxDataPagination(PageNumberPagination):
    page_size = 5  # Nombre d'éléments par page par défaut
    page_size_query_param = 'page_size'
    max_page_size = 100

class InfluxDataView(APIView):
    def get(self, request):
        """
        Récupère les données depuis InfluxDB en fonction des paramètres de requête (sensor_id, date_start, date_end).
        """
        try:
            # Récupérer les paramètres de la requête
            sensor_id = request.query_params.get('sensor_id')
            date_start = request.query_params.get('date_start', '-1h')
            date_end = request.query_params.get('date_end', 'now()')
            
            # Construire la requête Flux avec les dates dynamiques
            query = f'''
            from(bucket: "{INFLUXDB_BUCKET}")
            |> range(start: {date_start}, stop: {date_end})
            |> filter(fn: (r) => r._measurement == "pipeline_measurements")
            |> pivot(rowKey:["_time"], columnKey: ["_field"], valueColumn: "_value")
            '''

            # Ajouter le filtre sensor_id s'il est fourni
            if sensor_id:
                query += f'|> filter(fn: (r) => r.sensor_id == "{sensor_id}")'

            # Exécuter la requête
            query_api = client.query_api()
            tables = query_api.query(query)

            # Traiter les résultats
            results = []
            for table in tables:
                for record in table.records:
                    data = {
                        "time": record.get_time(),
                        "sensor_id": record.values.get("sensor_id"),
                        "location": record.values.get("location"),
                        "temperature": record.values.get("temperature"),
                        "pressure": record.values.get("pressure"),
                    }
                    results.append(data)

            # Pagination des résultats
            paginator = InfluxDataPagination()
            paginated_data = paginator.paginate_queryset(results, request)
            
            return paginator.get_paginated_response(paginated_data)

        except Exception as e:
            return Response(
                {"error": f"Erreur lors de la récupération et de l'enregistrement des données : {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
