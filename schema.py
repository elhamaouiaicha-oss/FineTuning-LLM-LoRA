"""Validation stricte du format des annotations fournies."""
import json

CATEGORIES = {"developpement", "bug", "reunion", "redaction", "analyse_donnees",
              "administratif", "support_client", "autre"}
PRIORITES = {"haute", "moyenne", "basse"}


def sans_doublons(paires):
    objet = dict(paires)
    if len(objet) != len(paires):
        raise ValueError("Clé répétée")
    return objet


def classification(texte):
    try:
        obj = json.loads(texte, object_pairs_hook=sans_doublons)
        if (isinstance(obj, dict)
                and set(obj) == {"categorie", "priorite", "bloquant"}
                and obj["categorie"] in CATEGORIES
                and obj["priorite"] in PRIORITES
                and type(obj["bloquant"]) is bool):
            return obj
    except (TypeError, ValueError):
        pass
    return None
