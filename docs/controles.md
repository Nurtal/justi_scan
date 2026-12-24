# Contrôles

Fichier généré par `python -m src.validate`. Ne pas modifier à la main.

| Contrôle | Vérifiés | Non vérifiables | Écarts connus | Écarts nouveaux |
|---|---:|---:|---:|---:|
| Les fichiers de `data/raw/` ont leur empreinte d'origine | 28 | 0 | 0 | 0 |
| Chaque valeur est retrouvée dans sa cellule d'origine | 98 988 | 0 | 0 | 0 |
| Les sous-totaux correspondent aux totaux publiés | 3 360 | 2 329 | 3 | 0 |
| Même grandeur, même valeur d'un tableau à l'autre | 2 121 | 0 | 6 | 0 |
| Séries longues et classeur 2023 publient les mêmes nombres | 12 | 3 | 0 | 0 |
| Effectifs, durées et montants positifs ou nuls ; effectifs entiers | 98 988 | 0 | 0 | 0 |
| Parts comprises entre 0 et 100 | 141 | 0 | 0 | 0 |
| Chaque ligne a une `source_ref` et une `unite_compte` | 98 988 | 0 | 0 | 0 |
| Valeur nulle si et seulement si un motif d'absence est donné | 98 988 | 0 | 0 | 0 |
| Vocabulaire du modèle respecté, aucun indicateur calculé | 98 988 | 0 | 0 | 0 |
| Aucun doublon sur la clé | 98 988 | 0 | 0 | 0 |
| Aucune année absente de la source n'est remplie, aucune ne manque | 100 | 0 | 0 | 0 |
| Base harmonisée : valeurs identiques aux extractions, catégories cohérentes | 8 129 | 0 | 0 | 0 |

« Non vérifiable » : le total ou une composante est masqué ou absent. Rien n'est déduit par différence.

## Écarts

- cond_annuel_2024 16!B33 : total 98623, somme 98627 (connu)
- cond_peines 2017 : total 555203, somme 555201 (connu)
- infostat_205 F7!E10 : part 0.0004, recalculée 0.0374 (connu)
- cond_annuel_2022 16!B215 / 16!B216 (connu)
- cond_annuel_2022 16!J215 / 16!J216 (connu)
- cond_annuel_2023 11!B28 / 6!D29 / 9!B29 (connu)
- cond_annuel_2023 16!B216 / 16!B217 (connu)
- cond_annuel_2023 16!G216 / 16!G217 (connu)
- cond_annuel_2023 16!J216 / 16!J217 (connu)

Les écarts connus viennent des fichiers publiés : voir [anomalies_sources.md](anomalies_sources.md).

## Vérification manuelle

**Pas encore faite.** L'échantillon de 5 % sera tiré sur la base harmonisée, une fois les rattachements validés.
