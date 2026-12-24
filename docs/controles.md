# Contrôles des extractions

Fichier généré par `python -m src.validate`. Ne pas modifier à la main.

| Contrôle | Vérifiés | Non vérifiables | Écarts connus | Écarts nouveaux |
|---|---:|---:|---:|---:|
| Les fichiers de `data/raw/` ont leur empreinte d'origine | 23 | 0 | 0 | 0 |
| Chaque valeur est retrouvée dans sa cellule d'origine | 35 592 | 0 | 0 | 0 |
| Les sous-totaux correspondent aux totaux publiés | 1 365 | 814 | 2 | 0 |
| Même grandeur, même valeur d'un tableau à l'autre | 659 | 0 | 0 | 0 |
| Effectifs, durées et montants positifs ou nuls ; effectifs entiers | 35 592 | 0 | 0 | 0 |
| Parts comprises entre 0 et 100 | 0 | 0 | 0 | 0 |
| Chaque ligne a une `source_ref` et une `unite_compte` | 35 592 | 0 | 0 | 0 |
| Valeur nulle si et seulement si un motif d'absence est donné | 35 592 | 0 | 0 | 0 |
| Vocabulaire du modèle respecté, aucun indicateur calculé | 35 592 | 0 | 0 | 0 |
| Aucun doublon sur la clé | 35 592 | 0 | 0 | 0 |
| Aucune année absente de la source n'est remplie, aucune ne manque | 89 | 0 | 0 | 0 |

« Non vérifiable » : le total ou une composante est masqué ou absent. Rien n'est déduit par différence.

## Écarts

- cond_annuel 16!B33 : total 98623, somme 98627 (connu)
- cond_peines 2017 : total 555203, somme 555201 (connu)

Les écarts connus viennent des fichiers publiés : voir [anomalies_sources.md](anomalies_sources.md).

## Vérification manuelle

0 valeurs vérifiées sur 1 795, 0 écart(s).

Dans `reports/verification_manuelle.csv`, ouvrir le fichier d'origine à la référence indiquée et recopier dans `valeur_lue` ce qui s'y trouve : le nombre, le marqueur (`nc`, `<5`…) ou `vide`. La valeur extraite n'est pas affichée, pour ne pas influencer la lecture. La comparaison est automatique.
