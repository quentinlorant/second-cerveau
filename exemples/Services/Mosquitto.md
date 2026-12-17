---
type: service
resume: "Serveur MQTT qui reçoit les messages des capteurs et les transmet aux programmes abonnés."
tags: [mqtt, capteur, conteneur]
maj: 2026-03-14
---

## À quoi ça sert

Faire circuler les mesures entre les capteurs et les programmes, sans qu'ils se connaissent.

## L'essentiel

| | |
|---|---|
| Adresse | `192.0.2.10`, port 1883 |
| Comptes | un par appareil, dans le fichier `passwd` |
| Mots de passe | gestionnaire de mots de passe, dossier « MQTT » |

## Commandes utiles

```bash
# Afficher les messages reçus (le mot de passe est dans ~/.config/mosquitto_sub)
mosquitto_sub -h 192.0.2.10 -t 'meteo/#' -v

# Ajouter un compte : le mot de passe est demandé
docker compose exec mosquitto mosquitto_passwd /mosquitto/config/passwd capteur-jardin
```

## Pièges

- **Connexion refusée depuis un autre appareil** : depuis la version 2, sans ligne `listener`, Mosquitto n'accepte que les connexions locales.
- **Nouveau compte ignoré** : redémarrer le conteneur pour relire le fichier `passwd`.

## Code

- Configuration : [mosquitto.conf](https://git.example.org/maison/services/mosquitto/mosquitto.conf)

## Liens

Dépend de : [[Docker Compose]]

Voir aussi : [[nftables]]
