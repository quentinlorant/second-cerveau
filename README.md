# Second cerveau

[![Contrôle](../../actions/workflows/controle.yml/badge.svg)](../../actions/workflows/controle.yml)

La méthode de ma base de connaissances technique : des notes **Obsidian** courtes et reliées, alimentées avec
une IA (**Claude**), où rien n'est écrit sans ma validation.

> **Mes notes ne sont pas publiées.** Ce dépôt contient la méthode, des modèles, un script de contrôle et des
> exemples fictifs.

---

## Sommaire

- [La démarche](#la-démarche)
- [Le principe](#le-principe)
- [Comment l'IA cherche](#comment-lia-cherche)
- [Comment l'IA archive](#comment-lia-archive)
- [Où l'humain valide](#où-lhumain-valide)
- [Outils utilisés](#outils-utilisés)
- [Ce qui existe, ce qui est prévu](#ce-qui-existe-ce-qui-est-prévu)
- [Structure du dépôt](#structure-du-dépôt)
- [Utilisation](#utilisation)
- [Licence](#licence)

---

## La démarche

Après une installation ou un dépannage, l'essentiel se perd vite : la raison d'un choix, la commande utile,
le piège à éviter. Le noter prend du temps, et une base mal rangée ne sert plus.

Ici, l'IA fait le travail de rédaction et de rangement, dans un cadre fixé à l'avance :

- **des règles écrites**, dans un fichier que l'IA lit à chaque session ;
- **des notes courtes**, toutes construites de la même façon, dans de simples fichiers Markdown ;
- **une lecture limitée** : l'IA trouve les bonnes notes sans parcourir toute la base ;
- **une validation humaine** avant chaque écriture ;
- **un contrôle automatique** de la forme : en-têtes, liens, secrets oubliés.

## Le principe

```mermaid
flowchart LR
    SRC["Travail terminé<br/>code, configuration, dépannage"]
    Q["Question"]
    IA["IA (Claude)"]
    REG["Méthode<br/>.claude/CLAUDE.md"]
    PLAN["Plan<br/>notes, liens, doutes"]
    OK{"Validation<br/>humaine"}
    VAULT[("Vault Obsidian<br/>privé")]
    CTRL["controle.py<br/>lecture seule"]
    REP["Réponse<br/>+ notes ouvertes"]

    REG -- "cadre" --> IA
    SRC -- "archiver" --> IA
    IA --> PLAN --> OK
    OK -- "accepté : l'IA écrit" --> VAULT
    OK -- "à corriger" --> PLAN
    Q -- "chercher" --> IA
    VAULT -- "résumés, liens,<br/>3 notes au maximum" --> IA
    IA --> REP
    VAULT --> CTRL
```

1. **Un sujet, une note.** Un sujet a sa note s'il se cherche seul ou si plusieurs autres s'en servent. Sinon,
   c'est une section.
2. **Chaque note commence par un en-tête** : type, résumé d'une phrase, tags, date de mise à jour.
3. **Les liens ont un sens** : « Dépend de » pour l'indispensable, « Voir aussi » pour l'utile.
4. **L'IA cherche du plus court au plus long** : résumés, liens, puis quelques notes.
5. **L'IA propose, l'humain valide**, et seulement ensuite les notes sont écrites.
6. **Le code fait foi** : une configuration versionnée n'est pas recopiée, la note pointe vers le fichier.
7. **Aucun secret dans les notes**, seulement l'endroit où il est rangé.

Le détail des règles est dans [docs/methode.md](docs/methode.md).

## Comment l'IA cherche

1. **Les résumés.** Une recherche de texte affiche les lignes `resume` et `tags`, sans ouvrir les notes.
2. **Les liens.** Pour savoir ce qui dépend d'un sujet, l'IA cherche son lien dans les lignes « Dépend de »,
   toujours sans ouvrir les notes.
3. **Trois notes au maximum.** Elle ouvre les plus utiles. Si elles ne suffisent pas, elle répond avec ce
   qu'elle a et propose d'en ouvrir d'autres.

La réponse se termine par la liste des notes ouvertes. Si l'information n'est pas dans la base, l'IA le dit.

Les deux premières étapes se reproduisent sur les exemples du dépôt :

```bash
# 1. Tous les résumés et tags
grep -rE --include='*.md' '^(resume|tags):' exemples

# 2. Ce qui dépend de Docker Compose
grep -rlE --include='*.md' '^Dépend de.*\[\[Docker Compose' exemples
```

## Comment l'IA archive

1. **Plan.** L'IA compare la source avec les notes existantes et le code des dépôts, en lecture seule. Elle
   présente les notes à créer ou à compléter, les liens, ce qu'elle laisse de côté et ses doutes.
2. **Validation.** Je corrige ou j'accepte le plan. Rien n'est écrit avant.
3. **Écriture.** L'IA écrit les notes prévues et met à jour leur date.

## Où l'humain valide

| Moment | Ce que fait l'IA | Ce que je décide |
|---|---|---|
| Recherche | ouvre 3 notes au maximum | en ouvrir d'autres ou non |
| Archivage | présente un plan | l'accepter, le corriger ou le refuser |
| Nouveau dossier | le propose | le créer ou non |
| Information incertaine | la marque « à vérifier » | la confirmer ou la retirer |

La validation repose sur les instructions données à l'IA. Les demandes d'autorisation de Claude Code, avant de
modifier un fichier, ajoutent une barrière technique si elles restent activées.

## Outils utilisés

| Outil | Rôle |
|---|---|
| [Obsidian](https://obsidian.md/) | lecture et écriture des notes, dans des fichiers Markdown locaux |
| [Claude Code](https://code.claude.com/docs) | recherche et archivage, selon les règles de `.claude/CLAUDE.md` |
| [Syncthing](https://syncthing.net/) | synchronisation chiffrée du vault entre le PC et le serveur |
| [Python 3](https://www.python.org/) | script de contrôle et générateur du graphe, sans dépendance |
| [3d-force-graph](https://github.com/vasturiano/3d-force-graph) | affichage des notes et de leurs liens en 3D dans un navigateur |
| [Ollama](https://ollama.com/) | modèles de langage locaux ; recherche dans les notes **prévue** |
| [GitHub Actions](https://docs.github.com/actions) | tests du script et contrôle des exemples de ce dépôt |

## Ce qui existe, ce qui est prévu

| Élément | État |
|---|---|
| Méthode, recherche et archivage avec Claude | en place |
| Synchronisation entre le PC et le serveur | en place |
| Graphe 3D des notes, sur le réseau privé | en place |
| Script de contrôle, lancé à la main sur le vault | en place |
| Recherche par le sens dans les notes, avec Ollama | **prévu** |

Le détail est dans [docs/architecture.md](docs/architecture.md). La partie serveur (Syncthing, graphe 3D, Ollama)
est déployée avec Ansible depuis un autre dépôt public : [homelab-project](https://github.com/quentinlorant/homelab-project).

## Structure du dépôt

```text
second-cerveau/
├── .github/workflows/
│   └── controle.yml            # Tests du script et contrôle des exemples
├── docs/
│   ├── methode.md              # Découpage, format, liens, configurations
│   ├── architecture.md         # PC, Syncthing, serveur, graphe, IA
│   └── controle.md             # Le script de contrôle
├── modeles/
│   ├── projet.md               # Un modèle par type de note
│   ├── service.md
│   ├── outil.md
│   └── instructions-ia.md      # Méthode à donner à l'IA
├── exemples/                   # Petit vault fictif : 6 notes reliées
│   ├── Projets/
│   ├── Services/
│   └── Outils/
├── outils/
│   ├── controle.py             # Contrôle d'un vault, en lecture seule
│   └── tests/
├── LICENSE
└── README.md
```

## Utilisation

Prérequis : Obsidian, Claude Code, et Python 3.10 ou plus récent pour le contrôle.

### Parcourir les exemples

Dans Obsidian, ouvrir le dossier `exemples/` comme coffre, puis partir de la note
[Station météo](<exemples/Projets/Station météo.md>).

### Appliquer la méthode à un vault

1. Créer les dossiers `Projets`, `Services` et `Outils` dans le vault.
2. Copier les instructions de l'IA. Si le vault a déjà un fichier `.claude/CLAUDE.md`, le compléter à la main :
   ```bash
   mkdir -p /chemin/du/vault/.claude
   cp -n modeles/instructions-ia.md /chemin/du/vault/.claude/CLAUDE.md
   ```
3. Dans ce fichier, remplacer `<dossier des dépôts>` et adapter les règles.
4. Lancer `claude` depuis le dossier du vault, puis demander par exemple :
   - « Qu'est-ce qui dépend de Docker Compose ? »
   - « Archive l'installation de ce service, à partir de ce dépôt. »

Pour écrire une note à la main, partir d'un des [modèles](modeles/).

### Contrôler un vault

```bash
python3 outils/controle.py /chemin/du/vault
```

Le script ne modifie rien et n'affiche jamais la valeur d'un secret. Vérifications, limites et codes de retour :
[docs/controle.md](docs/controle.md).

### Lancer les tests

```bash
python3 -m unittest discover -s outils/tests
```

## Licence

[MIT](LICENSE).
