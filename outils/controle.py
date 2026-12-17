#!/usr/bin/env python3
"""Contrôle un vault Obsidian, en lecture seule.

Vérifie les en-têtes, les titres de niveau 1, les liens cassés, les notes
isolées, les liens en double et les secrets probables. La valeur d'un secret
n'est jamais affichée.

Usage :
    python3 controle.py CHEMIN_DU_VAULT

Code de retour : 0 si tout est correct, 1 si un problème est trouvé,
2 si le contrôle n'a pas pu être lancé.
"""

import argparse
import os
import posixpath
import re
import sys
import unicodedata
from collections import namedtuple
from datetime import date
from urllib.parse import unquote

# Catégories, dans l'ordre d'affichage
LECTURE = "Fichiers illisibles"
EN_TETE = "En-têtes"
TITRE = "Titres de niveau 1"
CASSE = "Liens cassés"
ISOLEE = "Notes isolées"
DOUBLE = "Liens en double"
SECRET = "Secrets probables"
CATEGORIES = (LECTURE, EN_TETE, TITRE, CASSE, ISOLEE, DOUBLE, SECRET)

CHAMPS = ("type", "resume", "tags", "maj")
TAGS_MIN, TAGS_MAX = 2, 4

Probleme = namedtuple("Probleme", "categorie chemin ligne message")
Lien = namedtuple("Lien", "ligne cible")


# --- Lecture du vault -------------------------------------------------------

def normaliser(texte):
    """Forme de comparaison : accents composés, sans distinction de casse."""
    return unicodedata.normalize("NFC", texte).lower()


def lister_fichiers(vault):
    """Chemins relatifs des fichiers du vault, sans les éléments cachés."""
    fichiers = []
    for racine, dossiers, noms in os.walk(vault):
        dossiers[:] = sorted(d for d in dossiers if not d.startswith("."))
        for nom in sorted(noms):
            if not nom.startswith("."):
                relatif = os.path.relpath(os.path.join(racine, nom), vault)
                fichiers.append(relatif.replace(os.sep, "/"))
    return fichiers


def est_note(chemin):
    return chemin.lower().endswith(".md")


# --- Analyse d'une note -----------------------------------------------------

CLOTURE = re.compile(r"^[\s>]*(?:(?:[-*+]|\d+[.)])\s+)?(`{3,}|~{3,})(.*)$")
CODE_EN_LIGNE = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)")


def retirer_code(lignes):
    """Vide les blocs de code et le code en ligne, sans décaler les lignes."""
    resultat, ouverture = [], None
    for ligne in lignes:
        marque = CLOTURE.match(ligne)
        if ouverture:
            if (marque and marque.group(1)[0] == ouverture[0]
                    and len(marque.group(1)) >= len(ouverture)
                    and not marque.group(2).strip()):
                ouverture = None
            resultat.append("")
        elif marque and not (marque.group(1)[0] == "`" and "`" in marque.group(2)):
            ouverture = marque.group(1)
            resultat.append("")
        else:
            resultat.append(CODE_EN_LIGNE.sub(" ", ligne))
    return resultat


def fin_en_tete(lignes):
    """Indice de la ligne qui ferme l'en-tête, 0 s'il est absent, -1 s'il n'est pas fermé."""
    if not lignes or lignes[0].rstrip() != "---":
        return 0
    for indice, ligne in enumerate(lignes[1:], start=1):
        if ligne.rstrip() == "---":
            return indice
    return -1


def lire_champs(lignes):
    """Lit les clés simples d'un en-tête YAML : {clé: (ligne, valeur, lignes de suite)}."""
    champs, courant = {}, None
    for numero, ligne in enumerate(lignes, start=2):
        cle = re.match(r"^([\w-]+)\s*:(?:\s+(.*))?$", ligne)
        if cle:
            courant = cle.group(1)
            champs[courant] = (numero, (cle.group(2) or "").strip(), [])
        elif courant and ligne.strip() and not ligne.lstrip().startswith("#"):
            champs[courant][2].append(ligne.strip())
    return champs


def sans_guillemets(valeur):
    valeur = valeur.strip()
    if len(valeur) >= 2 and valeur[0] == valeur[-1] and valeur[0] in "\"'":
        return valeur[1:-1].strip()
    return valeur


def lire_tags(valeur, suite):
    """Accepte « [a, b] », « a, b » et une liste à tirets."""
    if valeur:
        bruts = valeur.strip("[]").split(",")
    else:
        bruts = [element[1:] for element in suite if element.startswith("-")]
    return [tag for tag in map(sans_guillemets, bruts) if tag]


def date_valide(valeur):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", valeur):
        return False
    try:
        date.fromisoformat(valeur)
    except ValueError:
        return False
    return True


def controler_en_tete(lignes, fin):
    """Retourne les couples (ligne, message) des défauts de l'en-tête."""
    if fin == 0:
        return [(1, "en-tête absent")]
    if fin == -1:
        return [(1, "en-tête non fermé (« --- » manquant)")]

    champs, defauts = lire_champs(lignes[1:fin]), []
    for nom in CHAMPS:
        if nom not in champs:
            defauts.append((1, f"champ « {nom} » absent"))
            continue
        ligne, valeur, suite = champs[nom]
        if nom == "tags":
            tags = lire_tags(valeur, suite)
            if not TAGS_MIN <= len(tags) <= TAGS_MAX:
                defauts.append((ligne, f"{len(tags)} tag(s), "
                                       f"attendu de {TAGS_MIN} à {TAGS_MAX}"))
            if any(tag != tag.lower() or re.search(r"\s", tag) for tag in tags):
                defauts.append((ligne, "tag avec une majuscule ou une espace"))
            continue
        if suite:
            # La recherche lit l'en-tête ligne par ligne : la suite serait perdue.
            defauts.append((ligne, f"champ « {nom} » sur plusieurs lignes"))
        elif not sans_guillemets(valeur):
            defauts.append((ligne, f"champ « {nom} » vide"))
        elif nom == "maj" and not date_valide(sans_guillemets(valeur)):
            defauts.append((ligne, "champ « maj » : date AAAA-MM-JJ attendue"))
        elif ": " in valeur and valeur[0] not in "\"'":
            defauts.append((ligne, f"champ « {nom} » : « : » dans le texte, "
                                   "guillemets nécessaires"))
    return defauts


def titres_niveau_1(lignes, debut):
    """Numéros des lignes qui portent un titre de niveau 1, code déjà retiré."""
    numeros = []
    for indice in range(debut, len(lignes)):
        if re.match(r"^ {0,3}#(?:\s|$)", lignes[indice]):
            numeros.append(indice + 1)
        elif (indice > debut and re.match(r"^ {0,3}=+\s*$", lignes[indice])
                and lignes[indice - 1].strip()):
            numeros.append(indice)  # titre souligné par des « = »
    return numeros


# --- Liens ------------------------------------------------------------------

LIEN_WIKI = re.compile(r"\[\[([^\[\]\n]+)\]\]")
LIEN_MARKDOWN = re.compile(
    r"\]\(\s*(?:<([^<>\n]+)>|((?:[^()\s<>]|\([^()\s]*\))+))"
    r"(?:\s+(?:\"[^\"]*\"|'[^']*'))?\s*\)")
ADRESSE = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|//)", re.IGNORECASE)


def extraire_liens(lignes):
    """Liens internes d'une note, code déjà retiré. La section visée est ignorée."""
    liens = []
    for numero, ligne in enumerate(lignes, start=1):
        for contenu in LIEN_WIKI.findall(ligne):
            # Dans un tableau, Obsidian écrit « [[Note\|texte]] ».
            cible = contenu.split("|")[0].rstrip("\\")
            cible = re.split(r"[#^]", cible)[0].strip()
            if cible and not ADRESSE.match(cible):
                liens.append(Lien(numero, cible))
        for entre_chevrons, simple in LIEN_MARKDOWN.findall(ligne):
            cible = entre_chevrons or simple
            if ADRESSE.match(cible):
                continue
            cible = unquote(cible.split("#")[0]).strip()
            if cible:
                liens.append(Lien(numero, cible))
    return liens


class Index:
    """Retrouve le fichier visé par un lien, à la manière d'Obsidian."""

    def __init__(self, fichiers):
        self.par_chemin = {normaliser(f): f for f in fichiers}
        self.par_nom = {}
        for fichier in fichiers:
            nom = posixpath.basename(normaliser(fichier))
            self.par_nom.setdefault(nom, []).append(fichier)

    def trouver(self, cible, source):
        cible = normaliser(cible).replace("\\", "/")
        dossier = posixpath.dirname(normaliser(source))
        # « Node.js » peut être une note : l'extension .md est essayée d'abord.
        for nom in (cible + ".md", cible):
            absolu = nom.lstrip("/")
            relatif = posixpath.normpath(posixpath.join(dossier, absolu))
            for chemin in (relatif, absolu):
                if chemin in self.par_chemin:
                    return self.par_chemin[chemin]
            candidats = self.par_nom.get(posixpath.basename(absolu), [])
            candidats = [c for c in candidats
                         if ("/" + normaliser(c)).endswith("/" + absolu)]
            if candidats:
                return min(candidats, key=lambda c: (c.count("/"), c))
        return None


# --- Secrets ----------------------------------------------------------------

# Formats reconnaissables : signalés dans tous les cas.
FORMATS_SECRETS = (
    ("clé privée", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY(?: BLOCK)?-----")),
    ("jeton GitHub", re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,}")),
    ("jeton GitLab", re.compile(r"glpat-[\w-]{16,}")),
    ("clé AWS", re.compile(r"(?<![A-Z0-9])(?:AKIA|ASIA)[A-Z0-9]{16}(?![A-Z0-9])")),
    ("jeton Slack", re.compile(r"xox[abeoprs]-[A-Za-z0-9-]{10,}")),
    ("clé Google", re.compile(r"AIza[\w-]{30,}")),
    ("clé d'API « sk- »", re.compile(r"(?<![\w-])sk-[\w-]{20,}")),
    ("clé Tailscale", re.compile(r"tskey-[\w-]{10,}")),
    ("jeton JWT", re.compile(r"eyJ[\w-]{8,}\.[\w-]{8,}\.[\w-]*")),
)

# Formats ambigus : signalés si la valeur (groupe « v ») n'est pas un exemple.
CONTEXTES_SECRETS = (
    ("identifiants dans une adresse",
     re.compile(r"[a-z][a-z0-9+.-]*://[^\s/:@]*:(?P<v>[^\s/@]+)@", re.IGNORECASE)),
    ("en-tête d'authentification",
     re.compile(r"\b(?:bearer|basic)\s+(?P<v>[\w.~+/=-]{16,})", re.IGNORECASE)),
    ("sujet ntfy", re.compile(r"(?<![\w.])ntfy\.sh/(?P<v>[\w-]{6,})", re.IGNORECASE)),
)

# « mot de passe : valeur », « API_KEY=valeur », « | Token | valeur | »
AFFECTATION = re.compile(
    r"(?:mots? de passe|password|passwd|passphrase|pwd|secret(?:[ _-]?key)?|token|jeton"
    r"|api[ _-]?key|private[ _-]?key|cl[ée](?: d['’]api| api| priv[ée]e| secr[èe]te))"
    r"[\"'`*_]*\s*[:=|]\s*[\"'`*_]*(?P<v>[^\s\"'`|]+)", re.IGNORECASE)

EXEMPLE = re.compile(r"^[<$%{\[(/~.]|^https?:|\*{3}|\.{3}|…|x{4}"
                     r"|ex[ae]mple|changeme|change-me|votre|your[_-]", re.IGNORECASE)


def ressemble_a_un_secret(valeur):
    """Écarte les mots courants : il faut 8 caractères, des lettres et autre chose."""
    valeur = valeur.rstrip(".,;:)")
    return (len(valeur) >= 8 and re.search(r"[^\W\d_]", valeur) is not None
            and re.search(r"[\d!@#$%^&*+=?]", valeur) is not None)


def reperer_secrets(texte):
    """Retourne les triplets (nature, début, fin). La valeur n'est jamais retournée."""
    trouves = [(nature, m.start(), m.end())
               for nature, motif in FORMATS_SECRETS for m in motif.finditer(texte)]
    for nature, motif in CONTEXTES_SECRETS:
        trouves += [(nature, m.start("v"), m.end("v")) for m in motif.finditer(texte)
                    if not EXEMPLE.search(m.group("v"))]
    for m in AFFECTATION.finditer(texte):
        debut, fin = m.span("v")
        deja_vu = any(d < fin and debut < f for _, d, f in trouves)
        if (not deja_vu and not EXEMPLE.search(m.group("v"))
                and ressemble_a_un_secret(m.group("v"))):
            trouves.append(("mot de passe, clé ou jeton", debut, fin))
    return trouves


def masquer(texte):
    """Retire toute valeur secrète d'un texte à afficher (nom de fichier, cible d'un lien)."""
    for _, debut, fin in sorted(reperer_secrets(texte), key=lambda s: s[1], reverse=True):
        texte = texte[:debut] + "[masqué]" + texte[fin:]
    return texte


# --- Contrôle du vault ------------------------------------------------------

def controler(vault):
    """Contrôle le vault. Retourne (nombre de notes, liste de problèmes)."""
    fichiers = lister_fichiers(vault)
    notes = [f for f in fichiers if est_note(f)]
    index = Index(fichiers)
    problemes = []
    relations = {}  # (source, cible) -> première ligne où le lien apparaît
    illisibles = set()

    def signaler(categorie, chemin, ligne, message):
        problemes.append(Probleme(categorie, chemin, ligne, message))

    for note in notes:
        try:
            with open(os.path.join(vault, note), encoding="utf-8-sig") as fichier:
                lignes = fichier.read().split("\n")
        except (OSError, UnicodeDecodeError) as erreur:
            illisibles.add(note)
            signaler(LECTURE, note, None, f"lecture impossible ({type(erreur).__name__})")
            continue

        fin = fin_en_tete(lignes)
        for ligne, message in controler_en_tete(lignes, fin):
            signaler(EN_TETE, note, ligne, message)

        debut_corps = fin + 1 if fin > 0 else 0
        texte = lignes[:debut_corps] + retirer_code(lignes[debut_corps:])
        for ligne in titres_niveau_1(texte, debut_corps):
            signaler(TITRE, note, ligne, "titre de niveau 1")

        for lien in extraire_liens(texte):
            cible = index.trouver(lien.cible, note)
            if cible is None:
                # La cible peut être un morceau de secret, que masquer() ne verrait pas.
                secret = reperer_secrets(lignes[lien.ligne - 1])
                nom = "[masqué]" if secret else lien.cible
                signaler(CASSE, note, lien.ligne, f"« {nom} » introuvable")
            elif est_note(cible) and cible != note:
                if (note, cible) in relations:
                    signaler(DOUBLE, note, lien.ligne,
                             f"« {cible} » déjà lié ligne {relations[note, cible]}")
                else:
                    relations[note, cible] = lien.ligne

        # Les secrets sont cherchés partout, y compris dans le code et l'en-tête.
        for numero, ligne in enumerate(lignes, start=1):
            for nature in sorted({s[0] for s in reperer_secrets(ligne)}):
                signaler(SECRET, note, numero, nature)

    for (source, cible), ligne in relations.items():
        if source < cible and (cible, source) in relations:
            signaler(DOUBLE, source, ligne,
                     f"lien dans les deux sens avec « {cible} » "
                     f"(ligne {relations[cible, source]})")

    reliees = {note for relation in relations for note in relation}
    for note in notes:
        if note not in reliees and note not in illisibles:
            signaler(ISOLEE, note, None, "aucun lien vers une autre note, ni depuis une autre")

    problemes.sort(key=lambda p: (CATEGORIES.index(p.categorie), p.chemin, p.ligne or 0))
    return len(notes), problemes


def afficher(nombre_notes, problemes):
    for categorie in CATEGORIES:
        groupe = [p for p in problemes if p.categorie == categorie]
        if not groupe:
            continue
        print(f"{categorie} ({len(groupe)})")
        for p in groupe:
            position = f"{p.chemin}:{p.ligne}" if p.ligne else p.chemin
            print("  " + masquer(position) + " : " + masquer(p.message))
        print()
    bilan = f"{len(problemes)} problème(s)" if problemes else "aucun problème"
    print(f"{nombre_notes} note(s) contrôlée(s), {bilan}.")


def main(arguments=None):
    analyseur = argparse.ArgumentParser(
        description="Contrôle un vault Obsidian, en lecture seule.",
        epilog="Code de retour : 0 sans problème, 1 avec problème, 2 si le contrôle est impossible.")
    analyseur.add_argument("vault", help="chemin du vault à contrôler")
    options = analyseur.parse_args(arguments)

    if not os.path.isdir(options.vault):
        print("Dossier introuvable.", file=sys.stderr)
        return 2
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    nombre_notes, problemes = controler(options.vault)
    if nombre_notes == 0:
        print("Aucune note Markdown dans ce dossier.", file=sys.stderr)
        return 2
    afficher(nombre_notes, problemes)
    return 1 if problemes else 0


if __name__ == "__main__":
    sys.exit(main())
