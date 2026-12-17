---
type: service
resume: "Base de données de séries temporelles, qui conserve les mesures des capteurs."
tags: [base-de-données, conteneur]
maj: 2026-03-12
---

## À quoi ça sert

Conserver des mesures datées et les relire rapidement par période.

## L'essentiel

| | |
|---|---|
| Interface | `http://192.0.2.10:8086` |
| Version | 2 |
| Organisation | `maison` |
| Jetons | gestionnaire de mots de passe, dossier « InfluxDB » |

### Réglage fait dans l'interface

**Load Data → Buckets → meteo → Settings** : « Delete Data » sur **Never**, pour garder toutes les mesures.

## Pourquoi ces choix

- **Un jeton par programme** : celui de Telegraf peut seulement écrire, celui du tableau de bord seulement lire.

## Pièges

- **Jeton affiché une seule fois**, à sa création : le ranger aussitôt, sinon en créer un autre.

## Code

- Service : [compose.yaml](https://git.example.org/maison/services/influxdb/compose.yaml)

## Liens

Dépend de : [[Docker Compose]]
