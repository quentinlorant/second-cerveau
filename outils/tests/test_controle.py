"""Tests de controle.py. Les faux secrets sont assemblés à l'exécution."""

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE / "outils"))

import controle  # noqa: E402

EN_TETE = '---\ntype: outil\nresume: "Une note."\ntags: [linux, notes]\nmaj: 2026-01-15\n---\n\n'
FAUX_JETON = "ghp_" + "a1B2" * 9
FAUX_MOT_DE_PASSE = "Tr0ub4dor" + "&3"


class CasVault(unittest.TestCase):
    """Crée un vault temporaire à partir d'un dictionnaire {chemin: contenu}."""

    def setUp(self):
        temporaire = tempfile.TemporaryDirectory()
        self.addCleanup(temporaire.cleanup)
        self.vault = Path(temporaire.name)

    def ecrire(self, fichiers):
        for chemin, contenu in fichiers.items():
            fichier = self.vault / chemin
            fichier.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(contenu, bytes):
                fichier.write_bytes(contenu)
            else:
                fichier.write_text(contenu, encoding="utf-8")

    def problemes(self, categorie, fichiers):
        self.ecrire(fichiers)
        _, trouves = controle.controler(str(self.vault))
        return [p for p in trouves if p.categorie == categorie]

    def lancer(self, chemin=None):
        sortie, erreurs = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(sortie), contextlib.redirect_stderr(erreurs):
            code = controle.main([str(chemin or self.vault)])
        return code, sortie.getvalue() + erreurs.getvalue()


class TestEnTete(CasVault):
    def messages(self, contenu):
        return [p.message for p in self.problemes(controle.EN_TETE, {"A.md": contenu})]

    def test_correct(self):
        self.assertEqual(self.messages(EN_TETE), [])

    def test_absent(self):
        self.assertEqual(self.messages("Texte\n"), ["en-tête absent"])

    def test_non_ferme(self):
        self.assertIn("non fermé", self.messages("---\ntype: outil\n")[0])

    def test_champ_absent_ou_vide(self):
        messages = self.messages("---\nresume:\ntags: [a, b]\nmaj: 2026-01-15\n---\n")
        self.assertEqual(messages, ["champ « type » absent", "champ « resume » vide"])

    def test_tags_en_liste_a_tirets(self):
        self.assertEqual(self.messages(
            EN_TETE.replace("tags: [linux, notes]", "tags:\n  - linux\n  - notes")), [])

    def test_tags_nombre_et_casse(self):
        self.assertIn("1 tag(s)", self.messages(EN_TETE.replace("linux, notes", "linux"))[0])
        self.assertIn("5 tag(s)", self.messages(EN_TETE.replace("linux, notes", "a,b,c,d,e"))[0])
        self.assertIn("majuscule", self.messages(EN_TETE.replace("linux", "Linux"))[0])

    def test_date(self):
        for valeur in ("15/01/2026", "2026-02-30", "20260115"):
            with self.subTest(valeur):
                self.assertIn("AAAA-MM-JJ",
                              self.messages(EN_TETE.replace("2026-01-15", valeur))[0])

    def test_resume_lisible_sur_une_ligne(self):
        self.assertIn("plusieurs lignes", self.messages(
            EN_TETE.replace('"Une note."', ">-\n  Une\n  note."))[0])
        self.assertIn("guillemets", self.messages(
            EN_TETE.replace('"Une note."', "Une note : courte."))[0])

    def test_fins_de_ligne_windows(self):
        self.assertEqual(self.messages(EN_TETE.replace("\n", "\r\n").encode()), [])


class TestTitre(CasVault):
    def lignes(self, corps):
        return [p.ligne for p in self.problemes(controle.TITRE, {"A.md": EN_TETE + corps})]

    def test_titre_niveau_1(self):
        self.assertEqual(self.lignes("# Titre\n"), [8])
        self.assertEqual(self.lignes("Titre\n=====\n"), [8])

    def test_autres_niveaux_tag_et_code(self):
        self.assertEqual(self.lignes("## Section\n\n#tag\n\n```bash\n# commentaire\n```\n"), [])

    def test_commentaire_dans_l_en_tete(self):
        self.assertEqual(
            self.problemes(controle.TITRE, {"A.md": EN_TETE.replace("type:", "# note\ntype:")}), [])


class TestLiens(CasVault):
    def casses(self, corps, **autres):
        fichiers = {"Outils/A.md": EN_TETE + corps, "Outils/B.md": EN_TETE}
        fichiers.update(autres)
        return [p.message for p in self.problemes(controle.CASSE, fichiers)]

    def test_lien_casse(self):
        self.assertEqual(self.casses("[[Absente]]"), ["« Absente » introuvable"])
        self.assertEqual(self.casses("[texte](Absente.md)"), ["« Absente.md » introuvable"])

    def test_formes_reconnues(self):
        for lien in ("[[B]]", "[[b]]", "[[B|texte]]", "[[B\\|texte]]", "[[B#Section]]", "![[B]]",
                     "[[Outils/B]]", "[[B.md]]", "[texte](B.md)", "[texte](../Outils/B.md#x)",
                     "[[#Section]]", "[texte](#section)", "[site](https://example.org/x.md)",
                     "[courriel](mailto:a@example.org)"):
            with self.subTest(lien):
                self.assertEqual(self.casses(lien), [])

    def test_noms_particuliers(self):
        self.ecrire({"Node.js.md": EN_TETE, "Été (1).md": EN_TETE, "img/schema.png": b"x"})
        self.assertEqual(self.casses(
            "[[Node.js]] [[E\u0301te\u0301 (1)]] [x](../%C3%89t%C3%A9%20(1).md) ![[schema.png]]"), [])

    def test_mauvais_dossier(self):
        self.assertEqual(len(self.casses("[[Projets/B]]")), 1)

    def test_code_ignore(self):
        for code in ("```\n[[X]]\n```", "~~~\n[[X]]\n~~~", "````\n```\n[[X]]\n````",
                     "- ```\n  [[X]]\n  ```", "`[[X]]`", "``a ` [[X]]``"):
            with self.subTest(code):
                self.assertEqual(self.casses(code), [])

    def test_lien_apres_un_bloc(self):
        self.assertEqual(len(self.casses("```\ncode\n```\n[[X]]")), 1)

    def test_dossier_cache(self):
        trouves = self.casses("[[Cachee]]", **{".trash/Cachee.md": "# Sans en-tête"})
        self.assertEqual(len(trouves), 1)
        self.assertEqual(controle.controler(str(self.vault))[0], 2)


class TestRelations(CasVault):
    def test_note_isolee(self):
        trouves = self.problemes(controle.ISOLEE, {
            "A.md": EN_TETE + "[[B]]", "B.md": EN_TETE,
            "C.md": EN_TETE + "[[C]] [[Absente]]\n```\n[[A]]\n```\n"})
        self.assertEqual([p.chemin for p in trouves], ["C.md"])

    def test_double_dans_une_note(self):
        trouves = self.problemes(controle.DOUBLE, {
            "A.md": EN_TETE + "[[B]]\n[[B|texte]]\n", "B.md": EN_TETE})
        self.assertEqual([(p.chemin, p.ligne) for p in trouves], [("A.md", 9)])

    def test_double_dans_les_deux_sens(self):
        trouves = self.problemes(controle.DOUBLE, {
            "A.md": EN_TETE + "[[B]]", "B.md": EN_TETE + "[[A]]"})
        self.assertEqual(len(trouves), 1)
        self.assertIn("deux sens", trouves[0].message)


class TestSecrets(CasVault):
    def natures(self, corps):
        return [p.message for p in self.problemes(controle.SECRET, {"A.md": EN_TETE + corps})]

    def test_detectes(self):
        for texte in (FAUX_JETON,
                      "-----BEGIN OPENSSH " + "PRIVATE KEY-----",
                      f"Mot de passe : `{FAUX_MOT_DE_PASSE}`",
                      f"| Mot de passe | {FAUX_MOT_DE_PASSE} |",
                      f"**Token** : {FAUX_MOT_DE_PASSE}",
                      f'DB_PASSWORD="{FAUX_MOT_DE_PASSE}"',
                      f"https://admin:{FAUX_MOT_DE_PASSE}@example.org/",
                      "Authorization: Bearer " + "abcd1234" * 3,
                      "curl -d test ntfy.sh/" + "alertes-k3j9",
                      f"```\npassword: {FAUX_MOT_DE_PASSE}\n```"):
            with self.subTest(texte):
                self.assertEqual(len(self.natures(texte)), 1)

    def test_textes_ordinaires(self):
        for texte in ("Mot de passe : rangé dans le gestionnaire de mots de passe",
                      "token = \"$INFLUX_TOKEN\"", "password: {{ vault_password1 }}",
                      "secret: <valeur-du-secret-1>", "password: ********",
                      "https://utilisateur:<motdepasse>@example.org",
                      "password_file /etc/app/passwd1", "jetons : 8192",
                      "Documentation : https://docs.ntfy.sh/publish/"):
            with self.subTest(texte):
                self.assertEqual(self.natures(texte), [])

    def test_valeur_jamais_affichee(self):
        self.ecrire({"A.md": EN_TETE + f"{FAUX_JETON}\n[[{FAUX_JETON}]]\n"
                                       f"[[password={FAUX_MOT_DE_PASSE}]]\n"
                                       "[[password=Azer" + "ty1#23456]]\n",
                     f"{FAUX_JETON}.md": "sans en-tête"})
        code, sortie = self.lancer()
        self.assertEqual(code, 1)
        self.assertIn("jeton GitHub", sortie)
        self.assertIn("[masqué]", sortie)
        self.assertNotIn(FAUX_JETON, sortie)
        self.assertNotIn(FAUX_MOT_DE_PASSE, sortie)
        self.assertNotIn("Azerty1", sortie)


class TestProgramme(CasVault):
    def test_code_0(self):
        self.ecrire({"A.md": EN_TETE + "[[B]]", "B.md": EN_TETE})
        self.assertEqual(self.lancer(), (0, "2 note(s) contrôlée(s), aucun problème.\n"))

    def test_code_1(self):
        self.ecrire({"A.md": EN_TETE})
        self.assertEqual(self.lancer()[0], 1)

    def test_code_2(self):
        self.assertEqual(self.lancer()[0], 2)  # aucune note
        self.assertEqual(self.lancer(self.vault / "absent")[0], 2)

    def test_fichier_illisible(self):
        trouves = self.problemes(controle.LECTURE, {"A.md": b"\xff\xfe\x00"})
        self.assertEqual(len(trouves), 1)

    def test_lecture_seule(self):
        self.ecrire({"A.md": EN_TETE + "[[B]] [[X]]", "Outils/B.md": "# B"})

        def etat():
            return {str(p): (p.stat().st_mtime_ns, p.read_bytes() if p.is_file() else None)
                    for p in [self.vault, *self.vault.rglob("*")]}

        avant = etat()
        self.lancer()
        self.assertEqual(etat(), avant)

    def test_exemples_du_depot(self):
        code, sortie = self.lancer(RACINE / "exemples")
        self.assertEqual(code, 0, sortie)


if __name__ == "__main__":
    unittest.main()
