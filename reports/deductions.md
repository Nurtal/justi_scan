# Ce qu'on peut déduire de la nomenclature et des données

> **Provisoire** : périmètre et rattachements non relus par un pénaliste. Les données de condamnation 2022-2024 sont provisoires, en partie estimées par le ministère.

Aucune valeur manquante n'est estimée ici. Chaque chiffre renvoie à sa cellule dans `deductions_chiffres.csv` ; les nombres de codes viennent de `config/perimetre.csv`. Contexte : [rapport complet](rapport.md).

| Niveau | Déduction |
| --- | --- |
| Établi | 1. La loi distingue finement les infractions, la publication les regroupe |
| Établi | 2. Une victime mineure enregistrée sur trois a moins de 10 ans |
| Établi | 3. Environ un tiers des condamnés, pour les faits les plus graves, sont mineurs |
| Établi | 4. Compter les condamnations sous-estime les infractions sanctionnées |
| Probable | 5. Des victimes mineures, dont des cas d'inceste, se cachent dans des lignes sans âge |
| Probable | 6. La ligne « autres atteintes aux mœurs » contient beaucoup d'exploitation |
| Impossible | 7. Ampleur réelle, taux de condamnation, récidive, volume des images |

## Établi

### 1. La loi distingue finement, la publication efface

Notre périmètre compte **86 codes NATINF** visant expressément une victime mineure. Dans les condamnations annuelles, ils se retrouvent dans **quatre lignes explicites** seulement, ou se perdent dans des lignes sans âge.

- **45 codes sur 86** concernent des infractions sans aucun chiffre isolé : images, corruption, sollicitation, prostitution et proxénétisme de mineurs.
- Les images à caractère pornographique de mineurs forment le groupe qui a **le plus de codes (22)**, et aucun chiffre.
- **14 codes** nomment l'inceste sur mineur, et 12 un moyen de communication en ligne. Aucune ligne publiée ne les isole.

**Déduction** : cette part du manque ne vient pas de la nomenclature. L'administration enregistre des codes assez précis : publier les condamnations par code, ou par groupe de codes, suffirait. Un nombre de codes ne dit rien du nombre de faits.

### 2. Les victimes enregistrées sont souvent très jeunes

Parmi les mineurs enregistrés comme victimes de violences sexuelles en 2025, **72,5 % ont moins de 15 ans** et **33,1 %, environ un sur trois, moins de 10 ans**.

| Âge de la victime, 2025 | Victimes enregistrées | Par année d'âge |
| --- | ---: | ---: |
| 0 à 4 ans | 8 843 | 1 769 |
| 5 à 9 ans | 16 343 | 3 269 |
| 10 à 14 ans | 30 023 | 6 005 |
| 15 à 17 ans | 20 958 | 6 986 |
| 18 à 19 ans | 8 415 | 4 208 |
| 20 à 24 ans | 13 706 | 2 741 |
| 25 à 29 ans | 8 901 | 1 780 |

Les tranches n'ont pas la même largeur : la dernière colonne les rend comparables. Le maximum est à **15-17 ans**, puis 10-14 ans. Les plus petits peuvent être sous-représentés, car ils signalent moins facilement les faits eux-mêmes.

### 3. Les auteurs ne forment pas un profil unique

| Âge des condamnés au moment des faits, en % | Moins de 18 ans, 2023 | 2024 | 40 ans et plus, 2023 | 2024 |
| --- | ---: | ---: | ---: | ---: |
| Viol, moins de 15 ans | n. p. | 32,0 | 23,0 | 22,5 |
| Atteinte ou agression, aggravée | 30,7 | 31,5 | 35,9 | 35,1 |
| Atteinte sans circ. aggravante | 0,0 | n. p. | 28,3 | n. p. |
| Autres atteintes aux mœurs | n. p. | n. p. | 38,2 | 41,6 |
| Toutes infractions, tous contentieux | 5,5 | 5,3 | 26,7 | 27,5 |

- Environ **un tiers** des condamnations pour viol sur mineur de moins de 15 ans, ou pour atteinte ou agression aggravée, vise une personne mineure au moment des faits. Tous contentieux confondus, c'est de 5,3 à 5,5 %.
- Plus tôt dans la procédure, **39,4 %** des mis en cause pour viol ou agression sexuelle sur mineur sont eux-mêmes mineurs (2017-2024).

**Déduction** : réduire le sujet à des adultes attirés par les enfants serait faux. Une part importante des faits condamnés se passe entre mineurs. Ces données n'observent aucun diagnostic : elles ne disent rien de la pédophilie, qui est une notion médicale. « Pédocriminalité » n'est pas non plus une catégorie juridique.

### 4. Les condamnations comptées sous-estiment les infractions sanctionnées

Une condamnation est classée selon sa seule infraction **principale**. Les autres infractions jugées en même temps sont dites « associées ».

| En %, 2022 / 2023 / 2024 | Condamnations visant plusieurs infractions | Infractions qui sont seulement associées |
| --- | ---: | ---: |
| Viol, moins de 15 ans | 74,8 / 78,3 / 81,4 | 19,0 / 28,0 / 34,9 |
| Atteinte ou agression, aggravée | 30,0 / 31,3 / 34,4 | 24,6 / 31,1 / 43,5 |
| Atteinte sans circ. aggravante | 26,1 / 26,1 / 31,0 | 21,3 / 20,3 / 25,4 |
| Autres atteintes aux mœurs | 58,3 / 56,6 / 57,7 | 58,1 / 57,9 / 61,1 |
| Toutes infractions, tous contentieux | 35,4 / 36,1 / 36,7 | 38,4 / 39,0 / 39,8 |

- Pour le viol sur mineur de moins de 15 ans, de 74,8 à 81,4 % des condamnations sanctionnent **plusieurs infractions**, contre de 35,4 à 36,7 % tous contentieux confondus. Cela ne veut pas dire plusieurs victimes : la source ne le précise pas.
- Pour les « autres atteintes aux mœurs sur mineurs », la majorité des infractions sanctionnées est **invisible** dans le nombre de condamnations : 1 820 condamnations en 2024, mais 4 677 infractions.

**Déduction** : les infractions de cette ligne sont souvent jugées avec une autre, qui peut être du même type. La source ne dit pas laquelle.

## Probable

### 5. Des mineurs se cachent sans doute dans les lignes « par ascendant ou autorité »

| Délai moyen entre faits et condamnation, en mois | 2022 | 2023 | 2024 |
| --- | ---: | ---: | ---: |
| Viol, moins de 15 ans | 97,4 | 104,1 | 99,5 |
| Viol par ascendant ou autorité * | 123,0 | 104,6 | 106,5 |
| Viol simple et autres * | 59,8 | 57,1 | 55,5 |
| Atteinte ou agression, aggravée | 70,1 | 72,4 | 79,8 |
| Agression par ascendant ou autorité * | 62,3 | 60,2 | 62,0 |
| Agression sexuelle * | 23,1 | 25,1 | 25,0 |

\* Âge de la victime non précisé par le libellé.

Les lignes « par ascendant ou personne ayant autorité » ont un délai long, proche de celui des victimes mineures et très supérieur à celui des lignes simples.

**Déduction probable** : ces lignes contiennent beaucoup de victimes mineures au moment des faits. Une partie relève sans doute de l'inceste, mais pas toute : une « personne ayant autorité » peut aussi être un enseignant ou un entraîneur. Autre explication possible du délai : l'emprise retarde aussi la parole de victimes majeures. Aucune part ne peut être chiffrée.

### 6. « Autres atteintes aux mœurs » contient sans doute beaucoup d'exploitation

| Confiscations pour 100 condamnations | 2022 | 2023 | 2024 |
| --- | ---: | ---: | ---: |
| Autres atteintes aux mœurs | 44,6 | 45,4 | 44,1 |
| Atteinte sans circ. aggravante | 21,7 | 23,9 | 16,8 |
| Atteinte ou agression, aggravée | 19,1 | 16,7 | 13,8 |
| Agression sexuelle * | 10,6 | 10,9 | 9,7 |
| Proxénétisme aggravé * | 67,8 | 66,0 | 74,1 |

Les confiscations y sont, selon l'année et la ligne comparée, environ deux à cinq fois plus fréquentes que dans les lignes d'atteinte ou d'agression sexuelle. Une condamnation peut comporter plusieurs mesures : ce n'est pas un pourcentage de condamnés.

**Déduction probable** : cette ligne comprend beaucoup d'infractions commises avec du matériel ou rapportant de l'argent, comme les images ou le proxénétisme. C'est un indice, pas une preuve : l'annexe 3 du rapport 2024 y range bien le proxénétisme de mineurs et l'« excitation de mineurs à la débauche », mais **ne cite pas les images**. Elle y place aussi des infractions sans caractère sexuel, comme la provocation à la mendicité ou le travail illégal d'enfants. Le total de la ligne n'est donc **ni une estimation, ni un plafond** pour l'exploitation sexuelle.

## Impossible avec ces sources

### 7. Ce qu'il ne faut pas chercher à déduire

- **L'ampleur réelle des violences** : seuls les faits enregistrés sont comptés.
- **Un taux de condamnation** : police, parquets et casier judiciaire ne suivent pas les mêmes personnes.
- **Le nombre d'affaires d'images, de sollicitation en ligne ou de prostitution de mineurs** : aucun chiffre isolé, aucun plafond démontrable.
- **La part de l'inceste** : des codes existent, aucun effectif n'est publié dans nos sources.
- **La récidive, le nombre de victimes par auteur, le lien entre auteur et victime** : absents des données utilisées.
- **L'effet d'une loi** : les dates coïncident parfois avec des variations, sans permettre d'en désigner la cause.

## Ce qui trancherait

Une seule publication lèverait la plupart de ces doutes : **les condamnations par code NATINF**, regroupées sur plusieurs années pour respecter le secret statistique. Voir [les lacunes de l'open data](../docs/lacunes.md).
