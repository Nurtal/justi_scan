# Dictionnaire de données

Base **provisoire** : les rattachements aux catégories attendent la relecture d'un pénaliste.

Fichiers de `data/final/`, en Parquet et en CSV. Reconstruction : `python -m src.pipeline`.

| Table | Contenu |
|---|---|
| `faits` | Une ligne par valeur publiée et rattachée à une catégorie |
| `sources` | Fichiers d'origine : adresse, licence, date de récupération, SHA-256 |
| `categories` | Catégories du projet, leur groupe, et si la victime est mineure |
| `correspondances` | Libellé publié vers catégorie, avec qualité et justification |
| `ruptures_series` | Changements à signaler dans toute lecture d'une évolution, et repères de réformes |

## Table `faits`

| Champ | Contenu |
|---|---|
| `source_id`, `fichier`, `source_ref` | Source, fichier et cellule d'origine (`6!E19` : feuille 6, cellule E19) |
| `annee` | Année de référence ; nulle si la valeur cumule plusieurs années |
| `periode` | Années cumulées, ex. `2017-2024` |
| `etape` | `enregistrement`, `orientation`, `condamnation`, `peine` |
| `unite_compte` | `victime`, `mis_en_cause`, `condamnation`, `infraction`, `peine` |
| `nature_infraction` | `crime`, `delit`, `contravention_5e` ; nulle si non précisée |
| `famille_source`, `libelle_source`, `colonne_source` | Textes publiés, non modifiés. Pour Infostat 205, `famille_source` est le titre de la figure |
| `categorie_id` | Catégorie du projet |
| `qualite_correspondance` | `exacte`, `partielle`, `aucune`. Aujourd'hui, toutes sont `partielle` |
| `statut_validation` | `a_valider` jusqu'à la relecture |
| `juridiction`, `type_condamnation` | `toutes` par défaut |
| `modalite` | Peine, quantum, mesure ou orientation ; `toutes` par défaut |
| `auteur_age`, `auteur_tranche_age` | `inconnu` si la source ne l'énonce pas : la juridiction ne suffit pas à le déduire |
| `victime_age`, `victime_tranche_age` | Âge publié, ou énoncé par le libellé |
| `indicateur`, `unite_mesure` | Voir ci-dessous |
| `valeur`, `valeur_publiee` | Nombre, et contenu brut de la cellule |
| `motif_absence` | Renseigné si `valeur` est nulle |
| `champ_geo` | `france_entiere`, `france_hors_com`, `region_XX` |
| `statut` | `definitif`, `semi_definitif`, `provisoire`, `non_precise` |
| `repetition_de` | Cellule qui publie déjà cette grandeur dans le même fichier. Filtrer sur « nul » pour ne rien compter deux fois |

## Indicateurs

| Indicateur | Sens |
|---|---|
| `effectif` | Nombre publié |
| `effectif_arrondi` | Nombre publié arrondi à la centaine (Infostat 205) |
| `duree_moyenne`, `duree_mediane` | Durée de la peine, en mois. Ne pas les comparer entre elles |
| `duree_moyenne_procedure` | Mois entre les faits et la condamnation |
| `amende_moyenne` | Euros |
| `part_des_…` | Pourcentage publié ; le nom donne le dénominateur |

## Motifs d'absence

| Motif | Publié |
|---|---|
| `secret_statistique_moins_de_5` | `<5` |
| `secret_statistique_5_ou_plus` | `nc` |
| `secret_statistique` | `secr.` |
| `sans_objet` | `so` ou `-` |
| `non_disponible` | `nd` |
| `cellule_vide` | rien |
| `anomalie_source` | contenu illisible |

## Précautions

- Le total des condamnations d'une infraction figure à l'étape `condamnation` (tableau 1) **et** à l'étape `peine`, modalité `toutes` (tableau 6). Choisir une seule étape.
- Les catégories se recoupent : ne pas les additionner.
- Ne jamais diviser l'effectif d'une source par celui d'une autre.
