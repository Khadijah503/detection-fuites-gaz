from itertools import groupby
from operator import itemgetter

from influxdb_client import InfluxDBClient
from rest_framework import status
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import APIView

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

            # Construire la requête Flux
            query = f'''
            from(bucket: "{INFLUXDB_BUCKET}")
            |> range(start: {date_start}, stop: {date_end})
            |> filter(fn: (r) => r._measurement == "pipeline_measurements")
            |> sort(columns: ["_time"], desc: false)
            |> pivot(rowKey:["_time"], columnKey: ["_field"], valueColumn: "_value")
            '''

            # Ajouter un filtre sensor_id si fourni
            if sensor_id:
                query += f'|> filter(fn: (r) => r.capteur == "{sensor_id}")'

            # Exécuter la requête
            query_api = client.query_api()
            tables = query_api.query(query)

            # Traiter les résultats
            results = []
            for table in tables:
                for record in table.records:
                    data = {
                        "time": record.get_time(),
                        "capteur": record.values.get("section"),
                        "pressure_predicted": record.values.get("pressure_predicted"),
                        "pressure": record.values.get("pressure"),
                    }
                    results.append(data)

            # Grouper les résultats par `time`
            grouped_results = self.group_by_time(results)

            # Pagination des résultats
            paginator = InfluxDataPagination()
            paginated_data = paginator.paginate_queryset(grouped_results, request)

            return paginator.get_paginated_response(paginated_data)

        except Exception as e:
            return Response(
                {"error": f"Erreur lors de la récupération des données : {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @staticmethod
    def group_by_time(results):
        """
        Groupe les données par `time`, en regroupant les capteurs pour chaque timestamp.
        """
        results.sort(key=itemgetter("time"))  # Trier par `time`
        grouped_results = []

        for time_key, group in groupby(results, key=itemgetter("time")):
            grouped_results.append({
                "time": time_key,
                "sensors": list(group)  # Inclut tous les capteurs et mesures pour ce temps
            })

        return grouped_results
