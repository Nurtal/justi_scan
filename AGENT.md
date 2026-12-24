# AGENT.md : Du signalement à la peine

Cartographie en données ouvertes du traitement pénal des violences sexuelles sur mineurs en France.

## 1. Mission

Construire une base ouverte, documentée et reproductible qui rassemble et harmonise les statistiques publiques sur le traitement pénal des violences sexuelles sur mineurs, puis en produire une analyse **descriptive**, comparée à des infractions de référence.

**Question de recherche :** que permettent de dire les données ouvertes sur le parcours pénal (enregistrement, orientation par le parquet, condamnation, peine) des violences sexuelles sur mineurs, par rapport à des infractions juridiquement proches, et où sont les lacunes ?

**Livrables**
1. Base harmonisée (Parquet et CSV) avec dictionnaire de données
2. Table de correspondance NATINF / NATAFF / libellés publiés
3. Pipeline reproductible et testé
4. Rapport d'analyse descriptive
5. Évaluation des lacunes de l'open data pénal

## 2. Règles impératives

1. **Open data uniquement.** Pas de CASD, pas de données sur habilitation, pas de décisions nominatives.
2. **Aucune donnée inventée.** Une valeur absente reste nulle, avec un motif. Pas d'imputation ni d'interpolation.
3. **Aucune conclusion causale.** Écrire « écart observé », jamais « différence de traitement », « laxisme » ou « sévérité ».
4. **Aucun taux de passage entre sources.** Elles ne suivent pas les mêmes personnes : ne jamais diviser un effectif d'une source par celui d'une autre.
5. **Ne pas mélanger les unités de compte** (victime, mis en cause, condamnation, infraction, peine) dans un même total ou graphique.
6. **Traçabilité complète.** Chaque valeur renvoie à un fichier, une feuille ou page, et une cellule ou un tableau.
7. **Ne pas contourner les blocages de site.** `justice.gouv.fr` refuse la lecture automatisée de certains fichiers. Dans ce cas, demander à l'humain de les déposer dans `data/raw/`.
8. **Aucune analyse visant des magistrats** ni tentative de réidentification de personnes.
9. **Ne pas modifier `data/raw/`.** Toute transformation passe par le code.

## 3. Sources

| ID | Source | Accès | Usage |
|---|---|---|---|
| `natinf` | Liste des infractions en vigueur | https://www.data.gouv.fr/datasets/liste-des-infractions-en-vigueur-de-la-nomenclature-natinf | Périmètre |
| `cond_infractions` | Condamnations selon l'infraction principale, 1990-2023 | https://www.justice.gouv.fr/sites/default/files/2025-05/Stat_condamnations_infractions_1990_2023_vf.xlsx | Séries longues |
| `cond_peines` | Condamnations selon les peines, 1990-2023 | https://www.justice.gouv.fr/sites/default/files/2025-05/Stat_condamnations_peine_1990_2023_vf.xlsx | Séries longues |
| `cond_annuel` | Classeur des condamnations 2024 (autres années : https://www.justice.gouv.fr/condamnations) | https://www.justice.gouv.fr/sites/default/files/2026-04/Condamnations_en_2024_en_ligne.xlsx | Peines, durées, amendes |
| `cond_rapport_2024` | Rapport annuel sur les condamnations en 2024 (version corrigée) | https://www.justice.gouv.fr/sites/default/files/2026-04/Rapport%20annuel%20sur%20les%20condamnations%20en%20France%20en%202024_corr_DP.pdf | Définitions, annexes |
| `infostat_205` | Viol et agression sexuelle sur mineur, 2017-2024 | https://www.justice.gouv.fr/sites/default/files/2025-11/Infostat_Justice_205.pdf | Orientations, peines, délais |
| `ssmsi_caract` | Caractéristiques des victimes et des mis en cause | https://www.data.gouv.fr/datasets/694410b463279019f7d95486/ | Enregistrement |
| `ssmsi_territoires` | Délinquance enregistrée par territoire | https://www.data.gouv.fr/datasets/621df2954fa5a3b5a023e23c | Contexte |

**Points connus, à confirmer dans les fichiers**
- Années absentes des séries longues (vérifié) : 1991, 1992 et 1995 à 1997 pour les infractions ; 1991, 1992 et 1994 à 1996 pour les peines.
- Les condamnations 2024 sont provisoires, avec environ 22 % de valeurs estimées.
- L'infraction principale est la plus grave : les infractions secondaires sont masquées.
- `infostat_205` s'appuie sur 59 codes NATINF, en France hors collectivités d'outre-mer. Une correction a été publiée le 11/03/2026 : utiliser la version corrigée.
- Les cours d'assises ne figurent pas dans Cassiopée : leurs condamnations viennent du Casier judiciaire.
- La liste NATINF ne couvre que les infractions en vigueur. Les codes abrogés sont à documenter à part.

**Hors périmètre pour l'instant :** les décisions pénales. Calendrier connu (septembre 2025) : 31/12/2027 pour les délits en première instance, 31/12/2028 pour les appels correctionnels et la matière criminelle. Revérifier ces dates avant de les citer.

## 4. Périmètre des infractions

Produire `config/perimetre.csv` :

`natinf, libelle, nataff, groupe, sous_groupe, victime_mineure, nature, date_debut, date_fin, justification, statut_validation`

**Groupe étudié**
- viol sur mineur
- agression sexuelle sur mineur
- atteinte sexuelle sur mineur
- exploitation sexuelle : pédopornographie, corruption de mineur, sollicitation, proxénétisme et recours à la prostitution de mineurs

**Groupes de référence, fixés avant de regarder les résultats**
- viol et agression sexuelle sur majeur, là où la source isole les majeurs (enregistrement) ; pour les condamnations, viol et agression sexuelle dont l'âge de la victime est indéterminé
- violences physiques graves sur mineur : crimes, et délits avec plus de 8 jours d'incapacité

Règles :
- `victime_mineure` vaut `oui`, `non` ou `indetermine`. Ne pas deviner à partir d'un libellé ambigu.
- Distinguer auteurs majeurs et mineurs dès que la source le permet.
- « Pédocriminalité » n'est pas une catégorie juridique : ne pas l'utiliser comme nom de variable.
- Toute ligne reste `a_valider` jusqu'à la relecture par un pénaliste.

## 5. Modèle de données

Table principale `faits`, au format long, une ligne par valeur publiée :

| Champ | Description |
|---|---|
| `source_id` | Identifiant de la section 3 |
| `source_ref` | Feuille et cellule, ou page et tableau |
| `annee` | Année de référence ; nulle si la valeur cumule plusieurs années |
| `periode` | Années cumulées, ex. `2017-2024` ; nulle si `annee` est renseignée |
| `etape` | `enregistrement`, `orientation`, `condamnation`, `peine` |
| `unite_compte` | `victime`, `mis_en_cause`, `condamnation`, `infraction`, `peine` |
| `nature_infraction` | `crime`, `delit`, `contravention_5e` ; nul si non précisé |
| `famille_source` | Ligne parente publiée : lève l'ambiguïté des libellés répétés |
| `libelle_source` | Libellé exact publié |
| `colonne_source` | En-tête de colonne exact publié |
| `categorie_id` | Catégorie harmonisée |
| `qualite_correspondance` | `exacte`, `partielle`, `aucune` |
| `auteur_age`, `auteur_tranche_age` | `majeur`, `mineur`, `ensemble`, `inconnu` ; tranche publiée, si elle existe |
| `victime_age`, `victime_tranche_age` | Mêmes valeurs. Ne jamais déduire l'âge de la victime de celui de l'auteur |
| `modalite` | Peine, quantum ou mesure publié, ou `toutes` |
| `indicateur` | Ex. `effectif`, `effectif_arrondi`, `duree_mediane`, `duree_moyenne`, `amende_moyenne`. Une part nomme son dénominateur : `part_des_poursuivables`, `part_des_condamnations` |
| `valeur`, `unite_mesure` | Valeur et unité (`nombre`, `pourcent`, `mois`, `euro`) |
| `valeur_publiee` | Contenu brut de la cellule, marqueur compris (`nc`, `<5`) |
| `juridiction` | Type de juridiction publié, ou `toutes` |
| `type_condamnation` | `toutes`, `infraction_unique`, `infractions_multiples` |
| `champ_geo` | Ex. `france`, `france_metropolitaine` |
| `statut` | `definitif`, `semi_definitif`, `provisoire`, `non_precise` |
| `motif_absence` | Renseigné si `valeur` est nulle |

Tables associées : `sources` (URL, date de récupération, empreinte SHA-256, licence), `categories`, `correspondances`, `ruptures_series`.

Ne jamais confondre durée moyenne et durée médiane, ni ferme, partiellement ferme et sursis total.

## 6. Organisation

```text
config/        perimetre.csv, sources.yaml
data/raw/      fichiers d'origine, jamais modifiés
data/interim/  extractions par source
data/final/    base harmonisée
src/           collect, extract, harmonize, validate, analyze
tests/
docs/          dictionnaire.md, decisions.md, lacunes.md
reports/
```

Pile par défaut : Python, Polars ou pandas, DuckDB, Parquet, pytest. Les volumes sont faibles : pas d'orchestrateur ni de serveur de base de données sans besoin démontré.

## 7. Étapes

### Étape 0 : audit de faisabilité (bloquante)
1. Récupérer les fichiers, ou lister ceux que l'humain doit fournir.
2. Inventorier feuilles, colonnes, libellés, années et unités.
3. Répondre à la question décisive : **les tableaux de peines isolent-ils les victimes mineures ?**
4. Rédiger `docs/audit.md`, puis **s'arrêter et demander validation**.

| Résultat | Suite |
|---|---|
| Oui, sur plusieurs années | Analyse comparative complète |
| Oui, partiellement | Analyse limitée aux années et catégories couvertes |
| Non | Peines traitées via `infostat_205` ; la base et l'analyse des lacunes deviennent l'apport principal |

### Étape 1 : périmètre
Construire `perimetre.csv`. **S'arrêter pour relecture par un pénaliste.**

### Étape 2 : extraction
Un extracteur par source. Pour les PDF, contrôler chaque valeur extraite contre la page d'origine.

### Étape 3 : harmonisation
Appliquer les correspondances, conserver les libellés d'origine, consigner chaque arbitrage dans `docs/decisions.md`.

### Étape 4 : validation
Exécuter les contrôles de la section 8.

### Étape 5 : analyse
- évolution des effectifs par étape, une figure par unité de compte
- structure des peines par catégorie
- durées et amendes, avec l'indicateur exact publié
- comparaison aux groupes de référence
- repères des réformes de 2018, 2021 et 2025, sans leur attribuer d'effet

Les données étant des comptages administratifs agrégés, ne pas calculer de p-valeurs par défaut. Signaler les petits effectifs.

### Étape 6 : restitution
Rapport, dictionnaire et `docs/lacunes.md` : ce qui manque, pourquoi, et quelle publication comblerait le manque.

## 8. Contrôles obligatoires

- Les sous-totaux correspondent aux totaux publiés, aux arrondis près.
- Les parts sont comprises entre 0 et 100, les effectifs sont positifs.
- Aucun doublon sur la clé source, `source_ref`, année, période, catégorie, âge de l'auteur, âge de la victime, indicateur, juridiction, type de condamnation, modalité.
- Chaque ligne a une `source_ref` et une `unite_compte`.
- Aucune année absente n'est remplie.
- Aucun indicateur ne combine deux sources au numérateur et au dénominateur.
- Un échantillon aléatoire de 5 % des valeurs, 30 au minimum, est revérifié à la main dans les documents d'origine.
- Le pipeline complet se relance depuis `data/raw/` avec une seule commande.

## 9. Quand s'arrêter et demander

- fichier inaccessible ou structure inattendue
- libellé dont le rattachement change un résultat
- écart inexpliqué avec un total publié
- fin des étapes 0 et 1
- toute idée d'ajouter une source non ouverte ou de modifier les groupes de référence

Présenter alors le problème, les options et une recommandation.

## 10. Limites à rappeler dans tout rapport

- Les faits non signalés sont invisibles.
- Les condamnations de l'année N portent souvent sur des faits bien plus anciens.
- Les écarts peuvent refléter la gravité, la preuve, les antécédents ou l'âge de l'auteur, non observés ici.
- Une requalification peut faire passer une affaire d'une catégorie à une autre.
- Les définitions légales et les règles d'enregistrement ont changé au cours de la période.

## 11. Définition de terminé

- [ ] Audit et périmètre validés par un humain
- [ ] Tous les contrôles de la section 8 passent
- [ ] Chaque chiffre du rapport est retrouvable dans sa source
- [ ] Dictionnaire, décisions et lacunes à jour
- [ ] Licences des sources vérifiées et citées
- [ ] Aucun énoncé causal dans le rapport
