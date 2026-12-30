"""Réévaluation hors ligne des réponses brutes."""
import json
from pathlib import Path
from schema import classification
from verifier_donnees import verifier


def analyser(nom, val):
    lignes = json.loads(Path(f"resultats/{nom}.json").read_text(encoding="utf8"))["details"]
    if len(lignes) != len(val) or {x["tache"] for x in lignes} != set(val):
        raise ValueError(f"{nom} : validation incomplète ou dupliquée")
    sorties = {}
    conformes = exactes = 0
    for ligne in lignes:
        tache = ligne["tache"]
        if ligne["attendu"] != val[tache]:
            raise ValueError(f"{nom} : annotation différente pour {tache}")
        sorties[tache] = ligne["reponse"]
        pred = classification(sorties[tache])
        conformes += pred is not None
        exactes += pred == val[tache]
        if pred and pred != val[tache]:
            for cle, attendu in val[tache].items():
                if pred[cle] != attendu:
                    print(f"{nom} | {tache} | {cle} : {pred[cle]} (attendu {attendu})")
    print(f"{nom} : format strict {conformes}/{len(val)}, exact strict {exactes}/{len(val)}")
    return sorties


if __name__ == "__main__":
    val = verifier()
    analyser("base", val)
    avant = analyser("lora", val)
    apres = analyser("fusionne", val)
    differences = sum(avant[t] != apres[t] for t in val)
    print(f"Réponses brutes différentes après fusion : {differences}")
