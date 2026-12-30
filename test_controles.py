import json
import tempfile
import unittest
from pathlib import Path
from schema import classification
from verifier_donnees import lire


class Controles(unittest.TestCase):
    def setUp(self):
        self.obj = dict(categorie="bug", priorite="haute", bloquant=False)
        self.texte = json.dumps(self.obj)

    def test_valide(self):
        self.assertEqual(classification(self.texte), self.obj)

    def test_format(self):
        for texte in ["[]", "null", "~~~json" + self.texte + "~~~", "{}",
                      '{"bloquant":true,' + self.texte[1:]]:
            with self.subTest(texte=texte):
                self.assertIsNone(classification(texte))

    def test_valeurs(self):
        for changement in [dict(bloquant=0), dict(bloquant="false"), dict(description=""),
                           dict(priorite="urgente"), dict(categorie=[])]:
            with self.subTest(changement=changement):
                self.assertIsNone(classification(json.dumps(self.obj | changement)))

    def test_doublon(self):
        ligne = Path("data/val.jsonl").read_text(encoding="utf8").splitlines()[0]
        with tempfile.TemporaryDirectory() as dossier:
            path = Path(dossier) / "exemple.jsonl"
            path.write_text(ligne + "\n" + ligne, encoding="utf8")
            with self.assertRaisesRegex(ValueError, "répétée"):
                lire(path)
