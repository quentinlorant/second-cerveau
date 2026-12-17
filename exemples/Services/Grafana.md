---
type: service
resume: "Tableaux de bord web, qui affichent sous forme de courbes les mesures enregistrées."
tags: [web, supervision, conteneur]
maj: 2026-03-12
---

## À quoi ça sert

Consulter les mesures depuis un navigateur.

## L'essentiel

| | |
|---|---|
| Interface | `http://192.0.2.10:3000` |
| Compte | gestionnaire de mots de passe, entrée « Grafana » |

### Réglage fait dans l'interface

**Connections → Data sources → Add data source → InfluxDB** :

| Champ | Valeur |
|---|---|
| Query language | `Flux` |
| URL | `http://influxdb:8086` |
| Organization | `maison` |
| Token | jeton de lecture, rangé dans le gestionnaire de mots de passe |

## Pièges

- **`localhost` ne fonctionne pas dans l'URL** : depuis le conteneur, il désigne le conteneur lui-même. Utiliser le nom du service.

## Code

- Service : [compose.yaml](https://git.example.org/maison/services/grafana/compose.yaml)

## Liens

Dépend de : [[InfluxDB]], [[Docker Compose]]
