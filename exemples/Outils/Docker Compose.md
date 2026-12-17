---
type: outil
resume: "Décrit des conteneurs dans un fichier YAML, pour les démarrer et les mettre à jour ensemble."
tags: [conteneur, linux]
maj: 2026-03-10
---

## À quoi ça sert

Recréer un service à l'identique à partir d'un fichier versionné.

## L'essentiel

- Un dossier par service, avec un fichier `compose.yaml`.
- Les secrets sont dans un fichier `.env`, hors du dépôt.

## Commandes utiles

```bash
docker compose up -d                          # démarrer ou appliquer un changement
docker compose logs -f                        # suivre les journaux
docker compose pull && docker compose up -d   # mettre à jour
```

## Pièges

- **`docker compose down -v`** supprime aussi les volumes nommés, donc les données.
- **Un port publié contourne les règles d'entrée du pare-feu** : Docker redirige le trafic avant la chaîne `input`. Publier sur une adresse précise, par exemple `192.0.2.10:8086:8086`.

## Liens

Voir aussi : [[nftables]]
