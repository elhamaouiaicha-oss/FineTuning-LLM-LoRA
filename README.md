# Activité pratique n°6 : fine-tuning LoRA d'un LLM

Adaptation de `Qwen/Qwen2.5-1.5B-Instruct` à la classification de tâches.
À partir d'une description en texte libre, le modèle produit un JSON :

```json
{"categorie": "bug", "priorite": "haute", "bloquant": true}
```

## Structure

| Fichier | Rôle |
|---|---|
| `commun.py` | Configuration et évaluation partagées |
| `01_evaluation_base.py` | Évaluation du modèle de base |
| `02_entrainement_lora.py` | Entraînement LoRA et sauvegarde de l'adaptateur |
| `03_evaluation_adapte.py` | Rechargement, évaluation et comparaison |
| `04_fusion.py` | Fusion, sauvegarde et vérification |
| `colab.ipynb` | Exécution sur Google Colab (GPU T4) |
| `data/` | 24 exemples d'entraînement, 7 de validation |
| `resultats/` | Scores, réponses, comparaison et courbe de loss |

## Exécution sur Google Colab

Ouvrez [Colab](https://colab.research.google.com/), importez colab.ipynb, sélectionnez un GPU T4 puis lancez toutes les cellules. Le notebook contient une copie autonome des scripts et des données. Si vous modifiez les fichiers Python, actualisez aussi cette copie. Les résultats du dépôt proviennent de la session originale.

Le fichier val.jsonl correspond au jeu de validation fourni. Les deux jeux utilisent la clé categorie pour le champ appelé category dans la consigne.

## Exécution locale

```bash
pip install -r requirements.txt
python 01_evaluation_base.py
python 02_entrainement_lora.py
python 03_evaluation_adapte.py
python 04_fusion.py
```

## Configuration

LoRA : `r=16`, `lora_alpha=32`, `lora_dropout=0.05`, `target_modules="all-linear"`.
Entraînement : 5 epochs, batch 4, accumulation 2, learning rate 2e-4.

## Critères d'évaluation

JSON valide, `categorie`, `priorite`, `bloquant` et correspondance exacte des trois champs.

## Limites

La validation ne contient que 7 exemples (un exemple pèse environ 14 points).
Elle sert aussi à choisir le meilleur checkpoint : les scores après fine-tuning sont
donc probablement un peu optimistes.

Les poids (adaptateur et modèle fusionné) ne sont pas versionnés à cause de leur taille.

## Résultats

Évaluation sur les 7 exemples de validation (GPU Tesla T4, Google Colab).

| Critère | Base | Après LoRA | Écart (points) |
|---|---|---|---|
| json_valide | 100% | 100% | +0 |
| categorie | 57% | 100% | +43 |
| priorite | 29% | 71% | +43 |
| bloquant | 86% | 71% | -14 |
| exact | 14% | 71% | +57 |

![Courbe de loss](resultats/loss.png)

### Analyse

- La correspondance exacte passe de 1 à 5 exemples sur 7.
- La catégorie est correcte sur les 7 exemples après fine-tuning (4 avant).
- La priorité progresse de 2 à 5 exemples sur 7.
- `bloquant` recule de 6 à 5 exemples sur 7. L'écart porte sur un seul exemple,
  ce qui est insuffisant pour conclure à une dégradation.
- Le parseur retire les balises Markdown et accepte les champs supplémentaires. Le score JSON mesure la lisibilité après nettoyage.

Piste d'amélioration : ajouter des exemples d'entraînement, surtout pour
`priorite` et `bloquant`, et utiliser un jeu de test distinct de la validation.


## Vérifier les résultats sans GPU

Depuis la racine du dépôt, avec Python 3.10 ou supérieur, lancez les commandes suivantes.

```bash
python -m unittest -v
python verifier_donnees.py
python audit.py
```

Ces contrôles relisent les données et les prédictions enregistrées. Ils ne relancent aucun entraînement.

| Mesure sur les réponses brutes | Base | LoRA | Fusion |
|---|---:|---:|---:|
| Objet JSON conforme au schéma fourni | 1/7 | 7/7 | 7/7 |
| Format conforme et trois valeurs correctes | 0/7 | 5/7 | 5/7 |

Le contrôle strict rejette les balises Markdown, les champs en trop et les clés répétées. Cela explique la différence avec le tableau initial. Les sept réponses brutes restent identiques après fusion.

### Analyse des deux erreurs après adaptation

| Tâche | Priorité attendue → prédite | Bloquant attendu → prédit |
|---|---|---|
| Plantage au démarrage sous Android 14 | haute → basse | vrai → faux |
| Remboursement pour une commande endommagée | haute → moyenne | faux → vrai |

Le modèle sous-estime la priorité dans les deux cas. Il manque un blocage et en signale un à tort. Ajouter des exemples de demandes urgentes avec et sans blocage aiderait à tester si le modèle distingue mieux ces deux critères sur un nouveau jeu de test.
