# Script de contrôle

[`outils/controle.py`](../outils/controle.py) vérifie qu'un vault respecte la [méthode](methode.md). Il signale les problèmes, la correction reste manuelle.

## En bref

| | |
|---|---|
| Prérequis | Python 3.10 ou plus récent, aucune dépendance |
| Accès | lecture seule |
| Fichiers contrôlés | notes `.md`, hors fichiers et dossiers cachés |
| Réseau | aucun |

## Utilisation

```bash
python3 outils/controle.py /chemin/du/vault
```

| Code de retour | Signification |
|---|---|
| 0 | aucun problème |
| 1 | au moins un problème |
| 2 | contrôle impossible : dossier introuvable, aucune note ou commande incorrecte |

Exemple de résultat :

```text
Liens cassés (1)
  Services/Exemple.md:24 : « Note absente » introuvable

Secrets probables (1)
  Services/Exemple.md:31 : mot de passe, clé ou jeton

12 note(s) contrôlée(s), 2 problème(s).
```

## Vérifications

| Vérification | Ce qui est signalé |
|---|---|
| En-têtes | en-tête absent ou non fermé ; champ `type`, `resume`, `tags` ou `maj` absent ou vide ; texte sur plusieurs lignes ou sans les guillemets nécessaires ; moins de 2 ou plus de 4 tags ; majuscule ou espace dans un tag ; date invalide |
| Titres de niveau 1 | `# Titre`, ou titre souligné par des `=` |
| Liens cassés | note ou pièce jointe introuvable |
| Notes isolées | aucun lien valide vers une autre note, ni depuis une autre |
| Liens en double | même note liée deux fois depuis une note, ou deux notes liées dans les deux sens |
| Secrets probables | clé privée, jeton au format connu, identifiants dans une adresse, sujet ntfy, valeur placée après « mot de passe », « token », « clé API »… |

Un fichier illisible, ou qui n'est pas en UTF-8, est aussi signalé.

### Liens reconnus

| Syntaxe | Traitement |
|---|---|
| `[[Note]]`, `[[Dossier/Note]]`, `![[Note]]` | vérifié |
| `[[Note\|texte]]`, `[[Note#Section]]` | la note est vérifiée, pas la section |
| `[texte](Note.md)`, `![](image.png)` | vérifié |
| `https://…`, `mailto:…` | ignoré |
| lien dans un bloc de code ou du code en ligne | ignoré |

### Secrets

- La recherche couvre toute la note, **y compris les blocs de code**.
- Seuls le fichier, la ligne et la nature du secret sont affichés, **jamais sa valeur**. Elle est aussi masquée dans les noms de fichiers et les cibles de liens.
- Les exemples évidents (`<valeur>`, `$VARIABLE`, `{{ variable }}`) et les chemins de fichiers sont ignorés.

Si un vrai secret est signalé, le retirer de la note ne suffit pas : il faut **le remplacer**, car il reste dans les anciennes versions et sur les autres appareils.

## Limites

- **Secrets « probables »** : un mot de passe composé seulement de lettres, trop court ou sans mot-clé à côté n'est pas détecté. Une valeur ordinaire peut aussi être signalée à tort.
- **En-têtes** : seule la syntaxe YAML simple utilisée par les modèles est lue.
- **Code indenté par quatre espaces** : il n'est pas reconnu comme du code, utiliser des blocs entourés de ` ``` `.
- **Contenu** : le script vérifie la forme. Il ne sait pas si une note est juste ou à jour.

## Tests

```bash
python3 -m unittest discover -s outils/tests
```

Les tests créent des vaults temporaires. Ils vérifient aussi que le script ne modifie aucun fichier et n'affiche pas les secrets.

À chaque envoi sur GitHub, [le workflow](../.github/workflows/controle.yml) lance ces tests et contrôle les [exemples](../exemples).
