from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from influxdb_client import InfluxDBClient
from .models import InfluxMeasurement

# Configuration InfluxDB
INFLUXDB_URL = "http://localhost:8086"
INFLUXDB_TOKEN = "your-super-secret-token"
INFLUXDB_ORG = "myorg"
INFLUXDB_BUCKET = "iot_data"

# Connexion InfluxDB
client = InfluxDBClient(url=INFLUXDB_URL, token=INFLUXDB_TOKEN, org=INFLUXDB_ORG)

class InfluxDataView(APIView):
    def get(self, request):
        """
        Récupère les données depuis InfluxDB et les stocke dans la base de données.
        """
        try:
            # Requête Flux
            query = f'''
            from(bucket: "{INFLUXDB_BUCKET}")
            |> range(start: -1h)  // Données de la dernière heure
            |> filter(fn: (r) => r._measurement == "pipeline_measurements")
            |> pivot(rowKey:["_time"], columnKey: ["_field"], valueColumn: "_value")
            '''
            query_api = client.query_api()
            tables = query_api.query(query)

            # Traitez les résultats
            results = []
            for table in tables:
                for record in table.records:
                    # Préparer les données
                    data = {
                        "time": record.get_time(),
                        "sensor_id": record.values.get("sensor_id", None),
                        "location": record.values.get("location", None),
                        "temperature": record.values.get("temperature", None),
                        "pressure": record.values.get("pressure", None),
                    }
                    
                    # Sauvegarder dans la base de données
                    InfluxMeasurement.objects.create(
                        time=data["time"],
                        sensor_id=data["sensor_id"],
                        location=data["location"],
                        temperature=data["temperature"],
                        pressure=data["pressure"],
                    )

                    # Ajouter aux résultats à retourner
                    results.append(data)

            return Response(results, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"error": f"Erreur lors de la récupération et de l'enregistrement des données : {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )