import os

from influxdb_client import InfluxDBClient

# Configuration de la connexion à InfluxDB
INFLUXDB_URL = os.environ.get("INFLUXDB_URL", "http://localhost:8086")
INFLUXDB_TOKEN = os.environ.get("INFLUXDB_TOKEN", "your-super-secret-token")
INFLUXDB_ORG = os.environ.get("INFLUXDB_ORG", "myorg")
INFLUXDB_BUCKET = os.environ.get("INFLUXDB_BUCKET", "iot_data")

client = InfluxDBClient(url=INFLUXDB_URL, token=INFLUXDB_TOKEN, org=INFLUXDB_ORG)
