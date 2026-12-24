# Lacunes de l'open data pénal

Ce que les sources ouvertes réunies ici ne permettent pas de dire sur le traitement pénal des violences sexuelles sur mineurs. État au 24/12/2026, **provisoire** : à revoir après la relecture du périmètre.

Ces constats portent sur les sources du projet (`AGENT.md`, section 3), pas sur tout ce qui existe. Quand la raison d'une lacune n'est pas donnée par la source, elle est notée « non précisée ».

## 1. Vue d'ensemble

| Manque | Raison | Publication qui le comblerait |
|---|---|---|
| Suivi des mêmes affaires, du signalement à la peine | Trois sources séparées, sans lien ouvert | Statistiques par cohorte d'affaires |
| Exploitation sexuelle des mineurs | Fondue dans des postes plus larges | Une ligne par infraction |
| Viol sur victime de 15 à 17 ans dans les classeurs annuels | Le seul libellé explicite vise les moins de 15 ans | Âge de la victime en trois classes |
| Victime majeure, pour comparer | Aucun libellé de condamnation ne la désigne | Même ventilation par âge |
| Peines par année, victimes mineures | Infostat 205 cumule 2017-2023 | Les mêmes figures, par année |
| Orientations avant 2017 et après 2024 | Hors de la période de l'étude | Mise à jour annuelle du tableur |
| Lien entre libellés et codes NATINF | Table non publiée dans nos sources | Table de passage officielle |
| Codes NATINF abrogés | La liste ne couvre que les infractions en vigueur | Liste historique avec dates |
| Durée de détention provisoire | « Compte tenu de la fiabilité de la donnée » (tableau 5) | Série fiabilisée |

## 2. Le parcours ne peut pas être reconstitué

Police et gendarmerie comptent des victimes et des mis en cause, les parquets des personnes orientées, le casier judiciaire des condamnations. Les dates, les unités et les personnes diffèrent.

Aucun taux de passage d'une étape à l'autre ne peut donc être calculé. En particulier, rapporter les condamnations d'une année aux plaintes de la même année n'aurait pas de sens : les faits condamnés sont souvent bien plus anciens.

Une exception, à l'intérieur d'une seule source : Infostat 205 suit l'orientation des personnes par les parquets, et publie ses propres pourcentages.

## 3. L'exploitation sexuelle est invisible

Cinq de nos catégories n'ont **aucune donnée isolée** : pédopornographie, corruption de mineur, sollicitation, proxénétisme avec victime mineure, recours à la prostitution de mineurs. Le périmètre leur consacre pourtant 45 codes NATINF.

- Dans les classeurs annuels, une partie relève d'« autres atteintes aux mœurs sur mineurs », sans détail.
- Le proxénétisme aggravé avec victime mineure est réparti entre ce poste, pour les délits, et « viol sur mineurs de moins de 15 ans », pour les crimes (rapport 2024, annexe 3). Le libellé « viol » est donc plus large que son nom.
- Infostat 205 et le SSMSI ne les isolent pas non plus.

## 4. L'âge de la victime manque presque partout

| Source | Âge de la victime |
|---|---|
| SSMSI, victimes | publié, par tranche |
| SSMSI, mis en cause | absent : l'âge publié est celui du mis en cause |
| SSMSI, régions | absent |
| Infostat 205 | mineure par définition, sans tranche d'âge |
| Classeurs annuels | seulement dans certains libellés |
| Séries 1990-2023 | absent |

Conséquence pour la comparaison : le groupe de référence des condamnations est « âge indéterminé », et non « majeur ». Il peut contenir des victimes mineures.

## 5. Les séries longues ne disent rien des mineurs

De 1990 à 2023, une seule ligne « viols » est publiée, toutes victimes confondues, sans ligne pour les agressions sexuelles. La série des peines n'est pas ventilée par infraction. Cinq années manquent dans chaque série : 1991, 1992 et 1995 à 1997 pour les infractions ; 1991, 1992 et 1994 à 1996 pour les peines.

Les classeurs annuels détaillés dont dispose le projet couvrent 2022 à 2024, en éditions provisoires.

## 6. Le secret statistique

Dans les classeurs annuels, 206 des 1 503 valeurs distinctes des catégories étudiées sont masquées (14 %). Dans le tableau 6, qui donne la nature des peines, c'est 26 sur 134 (19 %).

Ce masquage protège les personnes et n'est pas contesté ici. Nous ne recalculons aucune valeur par différence. Des regroupements d'années, comme dans Infostat 205, donneraient plus de détail sans exposer personne.

## 7. Durées : moyennes ou médianes, jamais les deux

Les classeurs annuels publient des durées moyennes, Infostat 205 des médianes. Les deux ne se comparent pas. Publier les deux, avec les effectifs, suffirait.

## 8. Des évolutions difficiles à lire

- **2023-2024** : 1 304 condamnations pour viol dans l'édition 2023, 1 892 dans l'édition 2024. Les documents réunis n'expliquent pas cet écart. Republier 2023 en édition semi-définitive, au même niveau de détail, permettrait de trancher.
- **Libellés et champs changeants** : voir la table `ruptures_series`.
- **Erreurs dans les fichiers publiés** : voir [anomalies_sources.md](anomalies_sources.md).

## 9. Accès et réutilisation

- `justice.gouv.fr` a refusé la lecture automatisée : ces fichiers doivent être téléchargés à la main, ce qui limite la reproductibilité.
- La licence des fichiers de `justice.gouv.fr` reste à vérifier. Ceux de data.gouv.fr sont sous Licence Ouverte 2.0.
- Les classeurs changent d'écriture d'une année à l'autre, ce qui oblige à adapter la lecture.

## 10. Hors de portée de toute statistique pénale

- Les faits non signalés.
- La gravité des faits, la preuve et les antécédents, qui peuvent expliquer des écarts entre peines.
- Les requalifications, qui font passer une affaire d'une catégorie à une autre.
- Les infractions secondaires : les tableaux de peines ne retiennent que l'infraction principale.
