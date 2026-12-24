# Audit de faisabilité (étape 0)

État au 24/12/2026. Statut : **validé le 24/12/2026**, recommandations retenues (voir `decisions.md`).

## 1. Question décisive

**Les tableaux de peines isolent-ils les victimes mineures ? Partiellement, de 2022 à 2024.** (2024 seulement au moment de l'audit ; les classeurs 2022 et 2023, déposés ensuite, ont la même structure.)

Suite prévue par `AGENT.md` : analyse limitée aux années et catégories couvertes. Des classeurs annuels antérieurs pourraient étendre la période ; leur existence et leur structure restent à vérifier.

## 2. Couverture par source

| Source | Étape | Années | Victimes mineures | Peines | État |
|---|---|---|---|---|---|
| `ssmsi_caract`, victimes | enregistrement | 2016-2025 | **oui**, par âge | sans objet | complet |
| `ssmsi_caract`, mis en cause | enregistrement | 2016-2025 | **non** : l'âge est celui du mis en cause | sans objet | complet |
| `ssmsi_territoires`, régions | enregistrement | 2016-2025 | non | sans objet | complet |
| `infostat_205` | orientation, peine | 2017-2024 annoncées | oui, selon son titre | à vérifier | **version corrigée manquante** |
| `cond_annuel` | condamnation, peine | 2022-2024, éditions provisoires | **partiel** | oui | complet |
| `cond_infractions` | condamnation | 29 années, 1990-2023 | non | non | complet |
| `cond_peines` | peine | 29 années, 1990-2023 | non | oui, toutes infractions | complet |
| `cond_rapport_2024` | définitions, nomenclature (annexe 3) | 2024 | partiel | non extrait | complet |
| `natinf` | périmètre | 13 versions, 2022-2026 | selon libellé | sans objet | complet |

L'étape `orientation` n'a aujourd'hui **aucune donnée** : elle dépend entièrement d'`infostat_205`.

## 3. Ce que le classeur 2024 permet

Condamnations selon l'infraction principale, tableau 1, colonne B.

**Victime mineure explicite**

| Libellé publié | Cellule | Condamnations |
|---|---|---|
| Viol sur mineurs de moins de 15 ans | A19 | 775 |
| Atteinte sexuelle sur mineur sans circonstance aggravante | A134 | 226 |
| Atteinte ou agression sexuelle sur mineur avec circonstances aggravantes | A135 | 2 380 |
| Autres atteintes aux mœurs sur mineurs | A136 | 1 820 |

**Âge de la victime indéterminé**

| Libellé publié | Cellule | Condamnations |
|---|---|---|
| Viol commis par plusieurs personnes | A17 | 124 |
| Viol avec circonstances aggravantes | A18 | 555 |
| Viol par ascendant ou personne ayant autorité | A20 | 164 |
| Viol simple et autres | A21 | 274 |
| Proxénétisme | A130 | nc |
| Proxénétisme aggravé | A131 | 614 |
| Agression sexuelle | A132 | 2 307 |
| Agression sexuelle avec circonstances aggravantes | A133 | 1 023 |
| Agression sexuelle par ascendant ou personne ayant autorité | A137 | 184 |

Conséquences :
- Les libellés explicites ne couvrent pas toutes les victimes mineures. Aucun libellé de viol ne vise les 15-17 ans.
- L'exploitation sexuelle n'est pas isolable : elle peut relever de « autres atteintes aux mœurs sur mineurs » ou du proxénétisme, sans détail publié.
- Les durées et amendes publiées sont des **moyennes**. Aucune médiane.
- La détention provisoire (tableau 5) n'est pas publiée pour 2018-2024.
- Auteurs mineurs : le tableau 6B suit la **juridiction**, le tableau 22 l'**âge au moment des faits**. Les deux ne sont pas interchangeables.

## 4. Points à trancher

### 4.1 Écart inexpliqué sur les viols
La série longue publie **1 304** « viols » pour 2023 (provisoire, `Feuil1!AD9`). Le classeur 2024 publie **1 892** « viols et autres crimes de nature sexuelle » (provisoire, `1!B16`), soit 45 % de plus. Dans le même temps, le total des condamnations passe de 543 851 à 559 444 (+3 %).

Hausse réelle, périmètre du libellé ou méthode d'estimation : les fichiers ne permettent pas de choisir.

**Recommandation :** ne pas prolonger la série longue avec 2024 tant que le rapport annuel, ou un classeur 2023, n'a pas éclairé ce point.

**Complément du 24/12/2026.** Le classeur 2023 publie lui aussi 1 304 (`1!B16`), sous le même libellé qu'en 2024. L'écart ne vient donc pas d'une différence entre la série longue et les classeurs. Il apparaît entre l'édition 2023 et l'édition 2024, et touche les cinq lignes de viol. Le rapport 2024 ne le commente pas. Il précise que les données provisoires sont robustes pour les structures, mais que leur évolution d'une année sur l'autre est plus délicate à utiliser (page 23), et que 2023 a depuis été révisée (+0,7 % de condamnations, page 7). La cause reste inconnue : ne pas commenter cette évolution comme une hausse établie.

### 4.2 Groupe de référence « sur majeur »
Aucun libellé de condamnation ne désigne une victime majeure. `AGENT.md` fixe pourtant ce groupe.

| Option | Conséquence |
|---|---|
| **A (recommandée)** : garder « sur majeur » pour l'enregistrement, où il existe ; pour les condamnations, comparer à un groupe nommé « âge de la victime indéterminé » | Comparaison possible, mais ce groupe contient aussi des victimes mineures |
| B : aucune comparaison entre violences sexuelles pour les condamnations | Plus strict, perd l'essentiel de la comparaison |
| C : traiter les libellés sans mention comme « sur majeur » | À écarter : contraire à la règle « ne pas deviner » |

### 4.3 Violences physiques de référence
Le classeur 2024 isole des victimes mineures : crimes (43), violences sur mineur de moins de 15 ans avec incapacité ≤ 8 jours (3 199) ou > 8 jours (511), autres violences envers mineurs (314).

Reste à définir « graves ». **Recommandation :** crimes et incapacité > 8 jours. Le choix doit être fait avant de comparer les peines.

### 4.4 NATAFF absente
La liste NATINF ouverte contient cinq colonnes : numéro, nature, qualification, texte de définition, texte de répression. **Pas de NATAFF.** Il n'y a pas non plus, dans les fichiers disponibles, de table reliant les libellés du Casier aux codes NATINF.

**Recommandation :** laisser `nataff` vide avec motif, sauf si une table officielle ouverte est trouvée. La correspondance sera au mieux `partielle`.

### 4.5 Dates de validité des codes
La liste NATINF ne donne pas de dates de début et de fin. Comparer les versions permet seulement d'encadrer une apparition ou une disparition entre deux publications, à partir de juillet 2022. Les codes abrogés avant cette date ne sont pas récupérables ainsi.

## 5. Contraintes pour l'extraction

- **Secret statistique** : `<5` et `nc` (≥ 5). `so` signifie sans objet. Ce ne sont pas des zéros. Une valeur masquée ne sera pas recalculée par différence.
- **Contrôles** : dans le tableau 6, 73 lignes sur 248 sont entièrement publiées et leurs sous-totaux sont tous exacts. Les 175 autres contiennent une valeur masquée et ne sont pas entièrement vérifiables.
- **Libellés répétés** : le tableau 1 a 248 lignes pour 233 libellés distincts. Le même libellé peut désigner un crime et un délit : la cellule et la famille doivent être conservées.
- **Libellés variables** : l'orthographe change entre tableaux, et les tableaux 1, 6 et 13 n'ont pas la même numérotation de lignes. Aucun rapprochement par position.
- **SSMSI** : « viols et tentatives de viols » est inclus dans « violences sexuelles », ne pas additionner. Les lignes « Ensemble » coexistent avec leur détail.
- **NATINF** : trois encodages et deux séparateurs selon les versions.
- **Clé des faits** : il faut ajouter `juridiction` et `type_condamnation`, sans quoi des valeurs différentes ont la même clé.

## 6. Ruptures et années absentes

| Élément | Constat |
|---|---|
| Années absentes, infractions | 1991, 1992, 1995 à 1997 |
| Années absentes, peines | 1991, 1992, **1994 à 1996** ; 1997 est présente |
| 1994 | Année touchée par l'amnistie de 1995 |
| 2016-2019 | Condamnations des tribunaux de police non disponibles |
| Depuis 2018 | Champ sans les collectivités d'outre-mer |
| Mars 2020 | Fin de la contrainte pénale, début de la détention à domicile comme peine |
| Statuts | 2022 semi-définitif, 2023 et 2024 provisoires ; 22 % des données 2024 estimées |

`AGENT.md` a été corrigé : les années absentes diffèrent entre les deux séries longues.

## 7. Licences

Les jeux data.gouv.fr sont sous Licence Ouverte 2.0. La licence des fichiers de `justice.gouv.fr` reste **à vérifier**.

## 8. Fichiers à déposer dans `data/raw/`

Le site `justice.gouv.fr` a refusé la lecture automatisée (code 400).

1. Infostat 205, **version corrigée du 11/03/2026**, et le **tableur associé à l'étude** (données des figures et liste des 59 codes NATINF), depuis [la page de l'étude](https://www.justice.gouv.fr/documentation/etudes-et-statistiques/viol-agression-sexuelle-mineur-quatre-personnes-mises-cause-dix-sont-mineures). L'édition du 24/11/2025 est refusée par `src/collect.py`.

Reçus le 24/12/2026 : rapport annuel 2024, classeurs 2022 et 2023.

## 9. Validation

- [x] Suite « analyse limitée aux années et catégories couvertes »
- [x] Groupe de référence : option A (4.2)
- [x] Définition des violences physiques graves (4.3)
- [x] `nataff` laissée vide (4.4)
- [x] Ajout de `juridiction` et `type_condamnation` au modèle
- [x] Correction des années absentes dans `AGENT.md`

## Reproduire

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.lock
.venv/bin/python -m src.collect
.venv/bin/python -m src.pipeline   # inventaire, périmètre, extractions, contrôles
.venv/bin/pytest
```
