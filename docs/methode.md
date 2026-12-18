# Méthode

Les règles suivies par l'IA et par moi pour écrire, relier et retrouver les notes. La version à donner à l'IA est dans [modeles/instructions-ia.md](../modeles/instructions-ia.md).

## En bref

| | |
|---|---|
| Contenu | technique et personnel, rien sur un employeur ou un client |
| Unité | un sujet = une note |
| Dossiers | `Projets`, `Services`, `Outils` |
| Format | Markdown, avec un en-tête YAML |
| Écriture | après validation d'un plan |

## Découpage

Un sujet a sa propre note dans deux cas :

- il **se cherche seul** ;
- **plusieurs sujets s'en servent**.

Sinon, c'est une section d'une note existante. Dans les [exemples](../exemples), Docker Compose a sa note car trois services en dépendent. Telegraf, utilisé par un seul projet, reste une section de ce projet.

- **Compléter plutôt que créer** : deux notes sur le même sujet finissent par se contredire.
- **Pas d'essais ratés**, sauf s'ils évitent de refaire l'erreur. Ils vont alors dans « Pièges ».

| Dossier | Ce qu'on y range | Exemple |
|---|---|---|
| `Projets` | ce qui répond à un besoin, en assemblant des services | [Station météo](<../exemples/Projets/Station météo.md>) |
| `Services` | ce qui tourne en continu | [Mosquitto](../exemples/Services/Mosquitto.md) |
| `Outils` | ce qu'on utilise ou configure | [Docker Compose](<../exemples/Outils/Docker Compose.md>) |

L'IA propose un nouveau dossier avant de le créer.

## Format d'une note

```yaml
---
type: service
resume: "Serveur MQTT qui reçoit les messages des capteurs et les transmet aux programmes abonnés."
tags: [mqtt, capteur, conteneur]
maj: 2026-03-14
---
```

| Champ | Règle | Pourquoi |
|---|---|---|
| `type` | projet, service ou outil | indique le modèle suivi |
| `resume` | une phrase, sur une seule ligne | c'est ce que l'IA lit en premier |
| `tags` | 2 à 4, en minuscules, déjà utilisés si possible | regroupe des notes sans lien direct |
| `maj` | date au format AAAA-MM-JJ | montre si la note est récente |

**Pas de titre de niveau 1** : Obsidian affiche déjà le nom du fichier.

Les sections sont toujours dans le même ordre, et seulement si elles servent :

| Section | Contenu |
|---|---|
| À quoi ça sert | le besoin, en une ou deux phrases |
| L'essentiel | adresses, emplacements, fonctionnement |
| Pourquoi ces choix | chaque choix avec sa raison |
| Commandes utiles | celles du quotidien |
| Pièges | symptôme, cause, solution |
| Problèmes connus | ce qui ne marche pas encore |
| Code | liens vers les fichiers, ou fichier complet |
| Liens | « Dépend de » et « Voir aussi » |

## Liens

| Lien | Quand l'utiliser | Exemple |
|---|---|---|
| **Dépend de** | le sujet ne fonctionne pas sans l'autre | Grafana dépend d'InfluxDB |
| **Voir aussi** | utile, mais pas indispensable | Mosquitto renvoie vers nftables |

- **Un seul sens** : si Grafana pointe vers InfluxDB, InfluxDB ne pointe pas vers Grafana. Obsidian affiche déjà les liens entrants.
- **Pas de lien pour un mot simplement cité** : chaque lien doit aider à comprendre ou à dépanner.
- **Les dépendances tiennent sur une ligne** : une recherche de texte suffit à répondre à « qu'est-ce qui dépend de ce sujet ? ».

## Configurations

| Cas | Ce que contient la note |
|---|---|
| Fichier versionné dans un dépôt | un lien vers le fichier |
| Fichier sans dépôt | le fichier complet, dans un bloc de code |
| Réglage fait dans une interface | où cliquer, et quelle valeur |
| Mot de passe, clé, token, sujet de notification | l'endroit où il est rangé, **jamais la valeur** |
| Gros fichier (vidéo, ISO, archive) | son emplacement, hors du vault ; le fichier n'y entre pas |

Le code fait foi : si une note et un dépôt se contredisent, la note est corrigée.

## Fiabilité

- **Source unique** : une information durable va dans le vault, pas seulement dans la mémoire de l'IA.
- **« À vérifier »** signale ce qui n'est pas confirmé.
- **Notes ouvertes citées** : chaque réponse de l'IA peut être contrôlée.
- **Absence dite clairement** : si la réponse n'est pas dans le vault, l'IA l'indique au lieu de la deviner.
