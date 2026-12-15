# Détection de fuites sur les pipelines de gaz : API temps réel

**1er Prix et Prix de la solution IA innovante, P.A.S. Challenge 2024 (SALTIS)**, équipe BrainX.

Les fuites sur les pipelines de gaz causent des pertes importantes, et leur détection reste souvent manuelle et lente. Notre solution compare en continu la pression mesurée par chaque capteur à la pression prédite par un modèle de machine learning : un écart anormal signale une fuite et permet de la localiser sur le tronçon concerné.

Ce dépôt contient l'**API back-end** de la plateforme.

## Aperçu

![L’interface de détection : pression mesurée, pression prédite et alerte de fuite.](docs/captures/slide-11.jpg)
*L’interface de détection : pression mesurée, pression prédite et alerte de fuite.*

![Étape 1 : analyse des données, corrélations entre capteurs et distribution des pressions.](docs/captures/slide-07.jpg)
*Étape 1 : analyse des données, corrélations entre capteurs et distribution des pressions.*

![Étape 2 : choix du modèle et R² obtenu pour chaque capteur.](docs/captures/slide-08.jpg)
*Étape 2 : choix du modèle et R² obtenu pour chaque capteur.*

![Étape 3 : données réelles et données simulées.](docs/captures/slide-09.jpg)
*Étape 3 : données réelles et données simulées.*

![Étape 4 : le détail d’un capteur, avec l’écart de pression et l’avertissement de fuite.](docs/captures/slide-10.jpg)
*Étape 4 : le détail d’un capteur, avec l’écart de pression et l’avertissement de fuite.*

![Le tracé du pipeline et l’emplacement des capteurs.](docs/captures/slide-12.jpg)
*Le tracé du pipeline et l’emplacement des capteurs.*

Plus de détails sur le [portfolio](https://khadijah503.github.io/#/projet/gaz).

## Architecture

```
Capteurs de pression ──MQTT──► InfluxDB ──► API Django REST ──► Interface Angular
                                   ▲                              (courbes, alertes)
                     Modèle ML ────┘  pression prédite
```

- Collecte des pressions des capteurs en temps réel (MQTT, base de séries temporelles InfluxDB).
- Modèle de prédiction de la pression : comparaison de régressions, de boosting et de réseaux de neurones ; les prédictions sont écrites dans InfluxDB à côté des mesures.
- API Django REST Framework qui sert les mesures et les prédictions, groupées par horodatage et paginées.
- Interface de supervision avec le détail par capteur et une alerte visuelle en cas d'écart.

## Points d'entrée de l'API

| Route | Rôle |
|---|---|
| `GET /api/influxdb/?section=&date_start=&date_end=` | mesures et pressions prédites de tous les capteurs, groupées par instant |
| `GET /api/capteur_data/<capteur>/?date_start=&date_end=` | historique d'un capteur |

## Lancer en local

```bash
pip install -r requirements.txt
export INFLUXDB_URL=http://localhost:8086 INFLUXDB_TOKEN=... INFLUXDB_ORG=... INFLUXDB_BUCKET=iot_data
export DJANGO_SECRET_KEY=une-cle-secrete
python manage.py migrate
python manage.py runserver
```

**Stack** : Python, Django REST Framework, InfluxDB, MQTT, scikit-learn, Keras, Angular, Grafana, Docker.

Projet d'équipe (BrainX) réalisé avec Mouhamadou Diouf Cissé ; ma part dans ce dépôt : la récupération des données depuis InfluxDB, la pagination et les filtres de l'API.
