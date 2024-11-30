from itertools import groupby
from operator import itemgetter

from .influxdb_client_connect import client, INFLUXDB_BUCKET
from rest_framework import status
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import APIView

class InfluxDataPagination(PageNumberPagination):
    page_size = 1000  # Nombre d'éléments par page par défaut
    page_size_query_param = 'page_size'
    max_page_size = 1000


class InfluxDataView(APIView):
    def get(self, request):
        """
        Récupère les données depuis InfluxDB en fonction des paramètres de requête (sensor_id, date_start, date_end).
        """
        try:
            # Récupérer les paramètres de la requête
            capteur = request.query_params.get('section')
            date_start = request.query_params.get('date_start', '-15m')
            date_end = request.query_params.get('date_end', 'now()')

            # Construire la requête Flux
            query = f'''
            from(bucket: "{INFLUXDB_BUCKET}")
            |> range(start: {date_start}, stop: {date_end})
            |> filter(fn: (r) => r._measurement == "pipeline_measurements")
            |> pivot(rowKey:["_time"], columnKey: ["_field"], valueColumn: "_value")
            |> sort(columns: ["_time"], desc: false)
            '''

            # Ajouter un filtre capteur si fourni
            if capteur:
                query += f'|> filter(fn: (r) => r["section"] == "{capteur}")'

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
                        "pressure_predicted": record.values.get("predicted_pressure"),
                        "pressure": record.values.get("pressure"),
                    }
                    results.append(data)

            # Grouper les résultats par `time`
            grouped_results = self.group_by_time(results)

            # Pagination des résultats
            paginator = InfluxDataPagination()
            paginated_data = paginator.paginate_queryset(grouped_results, request)

            # Formater la réponse paginée pour préserver la structure d'origine
            paginated_response = paginator.get_paginated_response(paginated_data)
            response_data = {
                "count": paginated_response.data["count"],
                "next": paginated_response.data["next"],
                "previous": paginated_response.data["previous"],
                "results": paginated_response.data["results"]
            }

            return Response(response_data, status=status.HTTP_200_OK)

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

            # Retourner les données
            return Response({"sensor_id": capteur, "results": results}, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"error": f"Erreur lors de la récupération des données : {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )