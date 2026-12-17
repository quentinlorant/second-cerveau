# Architecture

Où se trouvent les notes, comment elles circulent et ce que chaque composant peut lire ou écrire. La partie serveur (Syncthing, graphe 3D, Ollama) est déployée avec Ansible depuis un autre dépôt public : [homelab-project](https://github.com/quentinlorant/homelab-project).

## En bref

| Composant | Où | Accès aux notes | État |
|---|---|---|---|
| Obsidian | PC | lecture et écriture | en place |
| Claude Code | PC | lecture, écriture après validation | en place |
| `controle.py` | PC | lecture seule | en place |
| Syncthing | PC et serveur | copie des fichiers | en place |
| Générateur du graphe | serveur | lecture seule | en place |
| Ollama | serveur | aucun aujourd'hui | service en place, recherche dans les notes **prévue** |

## Principe

```mermaid
flowchart LR
    subgraph PC["PC"]
        OBS["Obsidian"]
        CC["Claude Code"]
        CTRL["controle.py"]
        VPC[("Vault")]
        STP["Syncthing"]
    end

    subgraph SRV["Serveur"]
        STS["Syncthing"]
        VSRV[("Copie du vault<br/>+ anciennes versions")]
        GEN["Générateur du graphe<br/>toutes les 15 min"]
        WEB["Serveur web<br/>page 3D"]
        OLL["Ollama<br/>modèles locaux"]
    end

    API["Service Claude<br/>(Internet)"]
    NAV["Navigateur"]

    OBS <--> VPC
    CC <--> VPC
    VPC --> CTRL
    CC <-- "texte lu, réponses" --> API
    VPC <--> STP
    STP <-- "chiffré (TLS)" --> STS
    STS <--> VSRV
    VSRV -- "lecture" --> GEN
    GEN -- "titres, dossiers,<br/>tags, liens" --> WEB
    WEB -- "réseau privé" --> NAV
    OBS -. "prévu : recherche<br/>par le sens" .-> OLL
```

1. **Le PC est le poste de travail.** Obsidian et Claude Code lisent et écrivent les mêmes fichiers Markdown locaux.
2. **Syncthing copie les changements** vers le serveur, toujours allumé, et inversement.
3. **Le serveur garde une copie** du vault et les anciennes versions des notes modifiées ou supprimées.
4. **Un script lit cette copie** toutes les 15 minutes et en tire le graphe.
5. **Une page web affiche le graphe en 3D**, sans ouvrir Obsidian.

## Synchronisation

- **Un partage par vault** : un appareil ne reçoit que les vaults qui lui sont donnés.
- **Échanges chiffrés** (TLS), entre appareils qui se sont acceptés mutuellement.
- **Accès à distance par un réseau privé** (VPN) : aucun port n'est ouvert sur Internet.
- **Fichiers d'état exclus** : les onglets ouverts sont propres à chaque appareil. La liste des exclusions n'est pas synchronisée, il faut donc la créer partout :

```text
.obsidian/workspace.json
.obsidian/workspace-mobile.json
```

**Syncthing n'est pas une sauvegarde** : une suppression se propage à tous les appareils. Les anciennes versions limitent le risque, mais ne remplacent pas une sauvegarde séparée.

**Fichier `.sync-conflict-…`** : la même note a été modifiée sur deux appareils hors ligne. Comparer les deux versions, garder la bonne, supprimer l'autre.

## Graphe

Chaque note est une sphère, chaque lien un trait. La taille dépend du nombre de liens, la couleur du dossier. Un lien vers une note absente donne une sphère grise.

- **Le contenu des notes n'est jamais exporté** : seulement les titres, les dossiers, les tags et les liens.
- **Le serveur web n'accède pas aux notes** : il sert, en lecture seule, les fichiers produits par le script.
- **Le graphe se recalcule** : il n'y a rien à sauvegarder.
- **Accès limité au réseau privé**, car les titres des notes sont déjà une information.

## IA

### Aujourd'hui : Claude

Claude Code est lancé depuis le dossier du vault. Il lit la méthode dans `.claude/CLAUDE.md`, puis cherche ou archive selon ces règles.

Claude fonctionne **en ligne** : les résumés et les notes lus pendant une session sont envoyés au service. C'est une raison de plus pour limiter les lectures et ne jamais écrire de secret dans une note.

### Prévu : recherche par le sens avec Ollama

Ollama fonctionne déjà sur le serveur, pour d'autres usages. **Il n'est pas encore relié aux notes.**

L'idée : un modèle d'*embeddings* transforme chaque note en une suite de nombres, proche de celle des notes au sens voisin. Une question trouverait alors une note qui n'emploie pas les mêmes mots, et ce calcul resterait sur le serveur.

## Code de la partie serveur

| Composant | Documentation dans `homelab-project` |
|---|---|
| Syncthing | [docs/syncthing.md](https://github.com/quentinlorant/homelab-project/blob/main/docs/syncthing.md) |
| Graphe 3D | [docs/graphe.md](https://github.com/quentinlorant/homelab-project/blob/main/docs/graphe.md) |
| Ollama | [docs/ollama.md](https://github.com/quentinlorant/homelab-project/blob/main/docs/ollama.md) |

## Évolutions prévues

- Recherche par le sens dans les notes, avec Ollama.
- Coloration du graphe par tag, en plus du dossier.
- Bibliothèque 3D servie localement : la page la charge aujourd'hui depuis Internet.
