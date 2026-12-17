---
type: projet
resume: "Relevé de la température et de l'humidité du jardin, enregistré et affiché sous forme de courbes."
tags: [météo, capteur, maison]
maj: 2026-03-14
---

## À quoi ça sert

Suivre la météo du jardin sur plusieurs années, sans service en ligne.

## L'essentiel

| | |
|---|---|
| Courbes | `https://meteo.example.org` |
| Capteur | carte ESP32, un relevé toutes les 5 minutes |
| Sujet MQTT | `meteo/jardin/mesures` |
| Message | `{"temperature": 12.4, "humidite": 71}` |

1. Le capteur envoie un message au serveur MQTT.
2. Telegraf le lit et l'écrit dans la base.
3. Le tableau de bord affiche les courbes.

## Pourquoi ces choix

- **MQTT plutôt qu'une écriture directe dans la base** : le capteur ne connaît pas la base, qui peut changer sans le reprogrammer.

## Pièges

- **Courbe interrompue** : vérifier d'abord l'alimentation du capteur, puis la réception des messages.
- **Autonomie sur batterie** : à vérifier, non mesurée en hiver.

## Code

`/etc/telegraf/telegraf.d/meteo.conf`, fichier sans dépôt, copié en entier :

```toml
[[inputs.mqtt_consumer]]
  servers = ["tcp://192.0.2.10:1883"]
  topics = ["meteo/+/mesures"]
  username = "telegraf"
  password = "$MQTT_PASSWORD"
  data_format = "json"

[[outputs.influxdb_v2]]
  urls = ["http://192.0.2.10:8086"]
  token = "$INFLUX_TOKEN"
  organization = "maison"
  bucket = "meteo"
```

Les deux variables sont dans `/etc/default/telegraf`, et leurs valeurs dans le gestionnaire de mots de passe, entrée « Telegraf ».

## Liens

Dépend de : [[Mosquitto]], [[InfluxDB]], [[Grafana]]
