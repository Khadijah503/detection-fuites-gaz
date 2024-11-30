from itertools import groupby
from operator import itemgetter

from .influxdb_client_connect import client, INFLUXDB_BUCKET
from rest_framework import status
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import APIView

class InfluxDataPagination(PageNumberPagination):
    page_size = 100  # Nombre d'éléments par page par défaut
    page_size_query_param = 'page_size'
    max_page_size = 1000


class InfluxDataView(APIView):
    def get(self, request):
        try:
            # Récupérer les paramètres de la requête
            capteur = request.query_params.get('section')
            date_start = request.query_params.get('date_start', '-30m')
            date_end = request.query_params.get('date_end', 'now()')

            # Construire la requête Flux
            query = f'''
            from(bucket: "{INFLUXDB_BUCKET}")
            |> range(start: {date_start}, stop: {date_end})
            |> filter(fn: (r) => r._measurement == "pipeline_measurements")
            |> pivot(rowKey:["_time"], columnKey: ["_field"], valueColumn: "_value")
            |> sort(columns: ["_time"], desc: true)
            '''

            if capteur:
                query += f'|> filter(fn: (r) => r["section"] == "{capteur}")'

            # Exécuter la requête
            query_api = client.query_api()
            tables = query_api.query(query)

            # Traiter les résultats
            results = []
            for table in tables:
                for record in table.records:
                    results.append({
                        "time": record.get_time(),
                        "capteur": record.values.get("section"),
                        "pressure_predicted": record.values.get("predicted_pressure"),
                        "pressure": record.values.get("pressure"),
                    })

            # Trier les résultats par date décroissante si nécessaire (précaution)
            results.sort(key=itemgetter("time"), reverse=True)

            # Pagination après tri
            paginator = InfluxDataPagination()
            paginated_data = paginator.paginate_queryset(results, request)

            return paginator.get_paginated_response(paginated_data)

        except Exception as e:
            return Response(
                {"error": f"Erreur lors de la récupération des données : {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class SensorSpecificView(APIView):
    """
    Vue pour récupérer les données d'un capteur spécifique avec une moyenne sur une période donnée.
    """
    def get(self, request, capteur):
        try:
            # Récupérer les paramètres optionnels pour la plage de dates
            date_start = request.query_params.get('date_start', '-1h')
            date_end = request.query_params.get('date_end', 'now()')

            # Construire la requête Flux
            query = f'''
                from(bucket: "{INFLUXDB_BUCKET}")
                  |> range(start: {date_start}, stop: {date_end})
                  |> filter(fn: (r) => r["_measurement"] == "pipeline_measurements")
                  |> filter(fn: (r) => r["_field"] == "pressure" or r["_field"] == "predicted_pressure")
                  |> filter(fn: (r) => r["section"] == "{capteur}")
                  |> pivot(rowKey: ["_time"], columnKey: ["_field"], valueColumn: "_value")
                  |> sort(columns: ["_time"], desc: true)
            '''

            # Exécuter la requête
            query_api = client.query_api()
            tables = query_api.query(query)

            # Traiter les résultats
            results = []
            for table in tables:
                for record in table.records:
                    results.append({
                        "time": record.get_time(),
                        "section": record.values.get("section"),
                        "pressure": record.values.get("pressure"),
                        "predicted_pressure": record.values.get("predicted_pressure"),
                    })

            # Trier par précaution (le tri est déjà effectué dans Flux)
            results.sort(key=lambda x: x["time"], reverse=True)

            # Pagination des résultats
            paginator = InfluxDataPagination()
            paginated_data = paginator.paginate_queryset(results, request)

            # Retourner la réponse paginée
            return paginator.get_paginated_response(paginated_data)

        except Exception as e:
            return Response(
                {"error": f"Erreur lors de la récupération des données : {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
