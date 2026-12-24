# Anomalies relevées dans les sources

Les valeurs sont conservées telles que publiées. Aucune n'est corrigée.

| Source | Référence | Constat | Traitement |
|---|---|---|---|
| `cond_peines` | `Nature_peine_principale`, année 2017 | Les peines totalisent 555 201 ; le total publié est 555 203 (écart de 2) | Valeurs conservées, écart signalé |
| `cond_annuel` 2024 | `16!B33`, délits | Total publié 98 623 ; ses composantes totalisent 98 627, valeur aussi publiée en `15!D4` | Valeur conservée, écart signalé |
| `cond_annuel` 2024 | `4!C241` | Contenu illisible : `15;3` | `valeur` nulle, motif `anomalie_source` |
| `cond_annuel` 2024 | `17!P91:R91` | Nombres isolés hors du tableau | Non extraits |
| `cond_annuel` 2024 | `7!A7` | « Homicides volontaires » indenté comme une sous-catégorie | Reconnu comme famille |
| `cond_infractions`, `cond_annuel` | `Feuil1!AD9`, `1!B16` | 1 304 viols en 2023, 1 892 viols et autres crimes sexuels en 2024 | Séries non reliées, voir `audit.md` 4.1 |
| `cond_annuel` 2022 | `16!A215:A216` | Deux lignes portent le même libellé, avec des valeurs différentes | Les deux sont conservées, distinguées par leur cellule |
| `cond_annuel` 2023 | `16!A216:A217` | Même défaut | Même traitement |
| `cond_annuel` 2023 | tableau 6, ligne 29 | Pas de ligne « Terrorisme », présente dans les autres tableaux : « Autres atteintes à la sûreté publique » y vaut 5, contre 0 en `9!B29` et `11!B28` | Valeurs conservées, écart signalé |
| `cond_rapport_2024` | pages 6 et 23 | Tribunaux de police absents « de 2016 à 2019 », puis « de 2016 à 2021 » | On retient 2016-2019, aussi indiqué par les deux séries longues |
| `infostat_205` | page 7, édition du 24/11/2025 | Phrase contradictoire sur la part des 13-15 ans | Édition écartée ; la version corrigée est utilisée |
| `infostat_205` | `F7!E10` | 0,00037 publié dans une colonne de pourcentages ; 1 condamnation sur 2 677 donne 0,037 % | Valeur conservée, écart signalé ; **ne pas la citer** |
| `infostat_205` | figures 2, 5 et 8 | Effectifs arrondis à la centaine : 39 000 + 69 000 majeurs, contre 107 998 en figure 3 | Indicateur distinct, `effectif_arrondi` |
| `infostat_205` | figure 8 | « Ensemble » ne compte que les mineurs dont l'âge précis est connu | Ne pas comparer aux mineurs de la figure 3 |

## Secret statistique

Une valeur masquée dans un tableau peut être publiée dans un autre. Exemple : les peines d'emprisonnement pour viol par ascendant sont masquées en `6!D20` et publiées en `9!B19` (32). Chaque cellule garde son propre statut. On peut citer la valeur publiée avec sa référence, mais aucune valeur masquée n'est recalculée par différence.
