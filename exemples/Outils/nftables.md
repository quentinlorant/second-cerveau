---
type: outil
resume: "Pare-feu de Linux, configuré par un fichier de règles chargé au démarrage."
tags: [réseau, sécurité, linux]
maj: 2026-03-10
---

## À quoi ça sert

Limiter les connexions entrantes du serveur aux services voulus.

## L'essentiel

- Règles dans `/etc/nftables.conf`, chargées par le service `nftables`.
- Entrée fermée par défaut, SSH ouvert au réseau `192.0.2.0/24`.

## Commandes utiles

```bash
sudo nft -c -f /etc/nftables.conf    # vérifier le fichier sans l'appliquer
sudo systemctl reload nftables       # appliquer
sudo nft list ruleset                # afficher les règles actives
```

## Pièges

- **Accès SSH perdu après une erreur** : garder une session ouverte pendant le changement.
- **`flush ruleset`** efface aussi les règles créées par Docker : redémarrer Docker ensuite.

## Code

- Règles : [nftables.conf](https://git.example.org/maison/serveur/nftables.conf)
