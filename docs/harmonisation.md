# Harmonisation

Fichier généré par `python -m src.harmonize`. Ne pas modifier à la main.

**Provisoire** : tous les rattachements attendent la relecture d'un pénaliste. Aucune conclusion ne doit en être tirée.

8129 valeurs rattachées, dont 7894 grandeurs distinctes. Les autres répètent un nombre déjà publié dans un autre tableau (`repetition_de`).

| Groupe | Catégorie | Source | Valeurs | Grandeurs distinctes | dont masquées ou absentes | Libellés | Années |
|---|---|---|---:|---:|---:|---:|---|
| etude | `agression_sexuelle_mineur` | `infostat_205` | 127 | 127 | 0 | 1 | 2017-2024 |
| etude | `atteinte_ou_agression_sexuelle_mineur` | `cond_annuel` | 390 | 378 | 49 | 1 | 2022-2024 |
| etude | `atteinte_sexuelle_mineur` | `cond_annuel` | 390 | 378 | 76 | 1 | 2022-2024 |
| etude | `autres_moeurs_mineur` | `cond_annuel` | 390 | 378 | 68 | 1 | 2022-2024 |
| etude | `viol_mineur` | `cond_annuel` | 387 | 369 | 58 | 1 | 2022-2024 |
| etude | `viol_mineur` | `infostat_205` | 127 | 127 | 0 | 1 | 2017-2024 |
| etude | `viol_mineur` | `ssmsi_caract` | 50 | 50 | 0 | 1 | 2016-2025 |
| etude | `viol_ou_agression_sexuelle_mineur` | `infostat_205` | 66 | 66 | 0 | 1 | 2017-2024 |
| etude | `violences_sexuelles_mineur` | `ssmsi_caract` | 50 | 50 | 0 | 1 | 2016-2025 |
| reference_sexuelle | `agression_sexuelle` | `cond_annuel` | 1170 | 1134 | 202 | 3 | 2022-2024 |
| reference_sexuelle | `viol` | `cond_annuel` | 1548 | 1476 | 314 | 4 | 2022-2024 |
| reference_sexuelle | `viol_majeur` | `ssmsi_caract` | 140 | 140 | 5 | 1 | 2016-2025 |
| reference_sexuelle | `violences_sexuelles_majeur` | `ssmsi_caract` | 140 | 140 | 0 | 1 | 2016-2025 |
| reference_violences | `violences_mineur_crime` | `cond_annuel` | 387 | 369 | 91 | 2 | 2022-2024 |
| reference_violences | `violences_mineur_itt_sup_8j` | `cond_annuel` | 390 | 378 | 87 | 1 | 2022-2024 |
| contexte | `proxenetisme` | `cond_annuel` | 780 | 756 | 178 | 2 | 2022-2024 |
| contexte | `toutes_infractions` | `cond_annuel` | 345 | 343 | 2 | 2 | 2022-2024 |
| contexte | `toutes_infractions` | `cond_infractions` | 29 | 29 | 0 | 1 | 1990-2023 |
| contexte | `toutes_infractions` | `cond_peines` | 377 | 377 | 48 | 13 | 1990-2023 |
| contexte | `viol_toutes_victimes` | `cond_annuel` | 387 | 370 | 44 | 3 | 2022-2024 |
| contexte | `viol_toutes_victimes` | `cond_infractions` | 29 | 29 | 0 | 1 | 1990-2023 |
| contexte | `viol_toutes_victimes` | `ssmsi_caract` | 100 | 100 | 0 | 1 | 2016-2025 |
| contexte | `violences_physiques_mineur` | `ssmsi_caract` | 50 | 50 | 0 | 1 | 2016-2025 |
| contexte | `violences_sexuelles_toutes_victimes` | `ssmsi_caract` | 100 | 100 | 0 | 1 | 2016-2025 |
| contexte | `violences_sexuelles_toutes_victimes` | `ssmsi_territoires` | 180 | 180 | 0 | 1 | 2016-2025 |

## Catégories sans aucune donnée publiée

`pedopornographie`, `corruption_mineur`, `sollicitation_mineur`, `proxenetisme_mineur`, `recours_prostitution_mineur`.

## Pièges de lecture

- Les catégories **se recoupent** : `viol_toutes_victimes` contient `viol_mineur` et `viol`. Ne jamais les additionner.
- Une catégorie peut réunir **plusieurs libellés** (quatre lignes pour `viol` dans les classeurs annuels). La base garde chaque ligne et n'en fait pas la somme.
- `viol_mineur` n'a pas le même contenu selon la source : moins de 15 ans dans les classeurs annuels, tous les mineurs dans Infostat 205 et au SSMSI.
- `viol` et `agression_sexuelle` (référence) peuvent contenir des victimes mineures.

## Libellés du sujet laissés sans catégorie

- `cond_annuel`, « Exhibition sexuelle » : hors de la section 4
- `cond_annuel`, « CVV envers mineur de moins de 15 ans avec incapacité <= 8j » : hors de la définition retenue des violences graves
- `cond_annuel`, « Autres violences envers mineurs » : gravité non précisée
- `cond_annuel`, « Meurtre sur mineur de moins de 15 ans » : homicide : famille distincte, voir cas limites
- `cond_annuel`, « ATTEINTES AUX MOEURS » : famille entière : mêle victimes mineures et majeures, exhibition et proxénétisme
- `cond_annuel`, « Autres atteintes aux moeurs » : contenu non détaillé, victime non énoncée

Les 284 libellés sans catégorie, presque tous étrangers au sujet (vols, circulation, etc.), restent dans `data/interim/extractions/`.
