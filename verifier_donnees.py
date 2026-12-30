"""Contrôles avant entraînement, sans dépendances externes."""
import json
from pathlib import Path
from schema import classification


def lire(path):
    exemples = {}
    for numero, ligne in enumerate(Path(path).read_text(encoding="utf8").splitlines(), 1):
        try:
            messages = json.loads(ligne)["messages"]
            if [m["role"] for m in messages] != ["system", "user", "assistant"]:
                raise ValueError("Ordre des rôles incorrect")
            if not all(isinstance(m["content"], str) and m["content"].strip() for m in messages):
                raise ValueError("Contenu vide ou invalide")
            tache = messages[1]["content"].strip()
            cible = classification(messages[2]["content"])
            if cible is None or tache in exemples:
                raise ValueError("Annotation invalide ou tâche répétée")
            exemples[tache] = cible
        except (KeyError, ValueError, TypeError) as erreur:
            raise ValueError(f"{path}:{numero} : {erreur}") from erreur
    if not exemples:
        raise ValueError(f"{path} vide")
    return exemples


def verifier():
    train, val = lire("data/train.jsonl"), lire("data/val.jsonl")
    commun = train.keys() & val.keys()
    if commun:
        raise ValueError(f"Tâches communes aux deux jeux : {commun}")
    print(f"{len(train)} exemples d’entraînement, {len(val)} de validation")
    return val


if __name__ == "__main__":
    verifier()
