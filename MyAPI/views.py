from django.shortcuts import render
from . forms import MyForm
from rest_framework import viewsets
from rest_framework.decorators import api_view
from django.core import serializers
from rest_framework.response import Response
from rest_framework import status
from django.http import JsonResponse
from rest_framework.parsers import JSONParser
from . models import GasLeakAlert
from . serializers import GasLeakAlertSerializer
import pickle
import joblib

import json
from sklearn import preprocessing # type: ignore
import pandas as pd # type: ignore


class gasleakView(viewsets.ModelViewSet):
	queryset = GasLeakAlert.objects.all()
	serializer_class = GasLeakAlertSerializer
		
@api_view(["POST"])
def leak(request):
    try:
        # Charger le modèle pré-entrainé
        mdl = joblib.load("/Users/mac/Documents/ChallengePAS/backend/MyAPI/model_package.pkl")

        # Les données envoyées dans la requête (par exemple, pressure, latitude, longitude, etc.)
        sensor_data = request.data

        # Préparation des données pour la prédiction
        # Assurez-vous de traiter correctement les données d'entrée selon le modèle
        input_data = [
            sensor_data['pressure'],  # Exemple de traitement, ajustez selon votre modèle
            sensor_data['latitude'],
            sensor_data['longitude'],
            # Ajoutez d'autres features si nécessaire
        ]
        
        # Appliquer la prédiction
        prediction = mdl.predict([input_data])  # Vous pouvez ajuster si vous devez transformer les données avant
        
        # Si une fuite est détectée (par exemple, 'high')
        if prediction == ['high']:  # Ou la valeur que votre modèle retourne pour les fuites importantes
            # Créer une alerte dans la base de données
            GasLeakAlert.objects.create(
                severity='high',
                latitude=sensor_data.get('latitude', 0.0),
                longitude=sensor_data.get('longitude', 0.0),
                pressure=sensor_data['pressure']
            )
            return Response({
                'status': 'success',
                'message': 'Fuite de gaz détectée, alerte enregistrée',
                'prediction': 'high'
            }, status=status.HTTP_200_OK)
        
        # Si aucune fuite importante n'est détectée
        return Response({
            'status': 'success',
            'message': 'Aucune fuite importante détectée',
            'prediction': 'no_leak'
        }, status=status.HTTP_200_OK)

    except ValueError as e:
        # En cas d'erreur, retour de l'erreur
        return Response({
            'status': 'error',
            'message': str(e)
        }, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        # Gestion d'autres exceptions
        return Response({
            'status': 'error',
            'message': 'Erreur interne : ' + str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
	