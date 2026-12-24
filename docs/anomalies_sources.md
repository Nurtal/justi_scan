# Anomalies relevées dans les sources

Les valeurs sont conservées telles que publiées. Aucune n'est corrigée.

| Source | Référence | Constat | Traitement |
|---|---|---|---|
| `cond_peines` | `Nature_peine_principale`, année 2017 | Les peines totalisent 555 201 ; le total publié est 555 203 (écart de 2) | Valeurs conservées, écart signalé |
| `cond_annuel` | `16!B33`, délits | Total publié 98 623 ; ses composantes totalisent 98 627, valeur aussi publiée en `15!D4` | Valeur conservée, écart signalé |
| `cond_annuel` | `4!C241` | Contenu illisible : `15;3` | `valeur` nulle, motif `anomalie_source` |
| `cond_annuel` | `17!P91:R91` | Nombres isolés hors du tableau | Non extraits |
| `cond_annuel` | `7!A7` | « Homicides volontaires » indenté comme une sous-catégorie | Reconnu comme famille |
| `cond_infractions`, `cond_annuel` | `Feuil1!AD9`, `1!B16` | 1 304 viols en 2023, 1 892 viols et autres crimes sexuels en 2024 | Séries non reliées, voir `audit.md` 4.1 |

## Secret statistique

Une valeur masquée dans un tableau peut être publiée dans un autre. Exemple : les peines d'emprisonnement pour viol par ascendant sont masquées en `6!D20` et publiées en `9!B19` (32). Chaque cellule garde son propre statut. On peut citer la valeur publiée avec sa référence, mais aucune valeur masquée n'est recalculée par différence.
