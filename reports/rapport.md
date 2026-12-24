# Du signalement à la peine : analyse descriptive

> **Version provisoire.** Le périmètre et les rattachements n'ont pas été relus par un pénaliste, et l'échantillon de valeurs n'a pas été vérifié à la main. Ne pas citer ces résultats comme définitifs.

Fichier généré par `python -m src.analyze`. Ne pas modifier à la main. Chaque chiffre est retrouvable dans `reports/chiffres.csv`, avec son fichier et sa cellule d'origine.

## L'essentiel

- **Enregistrement** : les victimes mineures de violences sexuelles enregistrées passent de 29 759 en 2016 à 76 167 en 2025. On ne peut pas dire si les faits ont augmenté ou s'ils sont davantage signalés.
- **Orientation** : 63,6 % des majeurs mis en cause pour viol ou agression sexuelle sur mineur entre 2017 et 2024 sont considérés comme non poursuivables.
- **Peines des majeurs, 2017-2023** : 94,3 % de peines entièrement fermes pour viol sur mineur, 22,8 % pour agression sexuelle sur mineur.
- **Comparaison** : la part de réclusion pour viol sur mineur de moins de 15 ans est dans la plage des autres libellés de viol. Le sursis total y est plus fréquent, mais il est prononcé presque toujours par des juridictions pour mineurs, qui ne prononcent qu'environ un tiers des condamnations.
- **Limite principale** : aucune source réunie ici ne permet de comparer victimes mineures et victimes majeures pour les condamnations.

## Comment lire ce rapport

- Chaque section repose sur une source et une unité de compte. Les personnes comptées ne sont pas les mêmes d'une section à l'autre : **aucun taux de passage** ne peut en être tiré.
- Un « écart observé » est une différence entre deux nombres publiés. Il ne dit rien de sa cause.
- Aucun libellé de condamnation ne désigne une victime majeure. La référence est donc « âge de la victime indéterminé », et peut contenir des mineurs.
- « Viol sur mineurs de moins de 15 ans » ne couvre pas les 15-17 ans, et inclut des faits de proxénétisme aggravé (rapport 2024, annexe 3).
- Les lignes pointillées des figures situent les lois du 3 août 2018, du 21 avril 2021 et du 6 novembre 2025. Aucun effet ne leur est attribué.
- Aucune p-valeur n'est calculée : ce sont des comptages administratifs, pas un échantillon.

## 1. Enregistrement par la police et la gendarmerie

![Victimes enregistrées](figures/1_victimes.png)

| Victimes enregistrées | 2016 | 2025 | Évolution |
| --- | ---: | ---: | ---: |
| Viols et tentatives de viols, victimes mineures | 7 609 | 25 786 | 239 % |
| Viols et tentatives de viols, victimes majeures | 7 168 | 24 614 | 243 % |
| Violences sexuelles, victimes mineures | 29 759 | 76 167 | 156 % |
| Violences sexuelles, victimes majeures | 22 152 | 56 182 | 154 % |

Les quatre effectifs ont plus que doublé entre 2016 et 2025. Les mineurs représentent 51,5 % des victimes de viols et tentatives enregistrées en 2016, et 51,2 % en 2025. Pour l'ensemble des violences sexuelles, c'est 57,3 % puis 57,6 %.

Ce sont des faits **enregistrés**. Une hausse peut venir de faits plus nombreux, de signalements plus fréquents, de faits anciens signalés plus tard ou de définitions élargies. Ces données ne permettent pas de les distinguer.

![Mis en cause](figures/2_mis_en_cause.png)

La figure 2 compte des **mis en cause**, et l'âge est le leur. La source ne dit pas si leurs victimes sont mineures : elle est donnée comme contexte.

## 2. Orientation par les parquets

![Orientations](figures/3_orientations.png)

De 2017 à 2024, 63,6 % des personnes majeures et 68,4 % des personnes mineures mises en cause sont considérées comme **non poursuivables** (viol et agression sexuelle sur mineur réunis). « Non poursuivable » est une catégorie juridique : elle ne signifie ni que les faits n'ont pas eu lieu, ni qu'ils ont eu lieu.

Pourcentages publiés, cumul 2017-2024, victimes mineures :

|  | Viol, auteurs majeurs | Agression, auteurs majeurs | Viol, auteurs mineurs | Agression, auteurs mineurs |
| --- | ---: | ---: | ---: | ---: |
| Classées car infraction insuffisamment caractérisée (% des non poursuivables) | 75,3 | 74,7 | 82,1 | 71,3 |
| Réponse pénale (% des poursuivables) | 92,5 | 92,3 | 92,7 | 92,9 |
| Poursuites (% des réponses pénales) | 97,8 | 90,7 | 89,8 | 61,6 |
| Mesures alternatives (% des réponses pénales) | 2,2 | 9,3 | 10,2 | 38,4 |
| Saisine du juge d'instruction (% des poursuites) | 98,6 | 26,5 | 94,7 | 8,2 |

Chaque pourcentage a son propre dénominateur : ils ne s'additionnent pas de haut en bas. Aucune source réunie ici ne donne la même information pour les victimes majeures : **aucune comparaison n'est possible à cette étape**.

## 3. Condamnations

![Condamnations de majeurs](figures/4_condamnations_majeurs.png)

En 2023, 491 condamnations de majeurs pour viol sur mineur et 2 074 pour agression sexuelle sur mineur (provisoire). S'y ajoutent, en cumul de 2017 à 2023, 1 460 condamnations de **mineurs** pour viol sur mineur et 5 436 pour agression sexuelle sur mineur.

Classeurs annuels, auteurs de tous âges, éditions provisoires :

| Condamnations, infraction principale | 2022 | 2023 | 2024 |
| --- | ---: | ---: | ---: |
| **Crimes : victime mineure (étudié)** |  |  |  |
| Viol, moins de 15 ans | 469 | 534 | 775 |
| **Crimes : âge de la victime indéterminé** |  |  |  |
| Viol à plusieurs † | 49 | 76 | 124 |
| Viol, circ. aggravantes | 334 | 361 | 555 |
| Viol par ascendant ou autorité | 134 | 139 | 164 |
| Viol simple et autres | 219 | 194 | 274 |
| **Crimes : violences sur mineur (référence)** |  |  |  |
| Violences criminelles † | 31 | 41 | 43 |
| **Délits : victime mineure (étudié)** |  |  |  |
| Atteinte ou agression, aggravée | 2 524 | 2 498 | 2 380 |
| Atteinte sans circ. aggravante | 203 | 184 | 226 |
| Autres atteintes aux mœurs | 1 486 | 1 629 | 1 820 |
| **Délits : âge de la victime indéterminé** |  |  |  |
| Agression sexuelle | 2 114 | 2 188 | 2 307 |
| Agression, circ. aggravantes | 912 | 944 | 1 023 |
| Agression par ascendant ou autorité | n. p. | 181 | 184 |
| **Délits : violences sur mineur (référence)** |  |  |  |
| Violences, plus de 8 jours d'ITT | 418 | 448 | 511 |

† Moins de 100 condamnations au moins une année : de petites variations y pèsent lourd. « n. p. » : non publié (secret statistique).

**Ne pas lire 2023-2024 comme une hausse établie** pour les viols. L'écart touche les cinq lignes, apparaît entre deux éditions provisoires, et reste inexpliqué (`docs/audit.md`, 4.1).

![Viols 1990-2023](figures/5_viols_1990_2023.png)

La série longue ne distingue pas l'âge des victimes. Elle ne dit **rien** des mineurs et n'est pas prolongée avec 2024.

## 4. Structure des peines

### 4.1 Victimes mineures, auteurs majeurs, 2017-2023

![Peines des majeurs](figures/6_peines_majeurs.png)

Pour les majeurs condamnés, la réclusion ou l'emprisonnement entièrement ferme représente 94,3 % des peines pour viol sur mineur, et 22,8 % pour agression sexuelle sur mineur. Le premier est un crime, le second un délit : les peines encourues ne sont pas les mêmes.

Quanta médians, en mois :

| Auteurs majeurs | Partie ferme | Sursis partiel | Sursis total |
| --- | ---: | ---: | ---: |
| Viol sur mineur | 144 | 36 | 60 |
| Agression sexuelle sur mineur | 18 | 18 | 12 |

### 4.2 Crimes : comparaison aux groupes de référence, 2022-2024

![Peines, crimes](figures/7_peines_crimes.png)

| En %, 2022 / 2023 / 2024 | Réclusion | Prison, tout ferme | Sursis partiel | Sursis total |
| --- | ---: | ---: | ---: | ---: |
| **Victime mineure (étudié)** |  |  |  |  |
| Viol, moins de 15 ans | 50,5 / 52,1 / 47,6 | 16,2 / n. p. / 23,4 | 11,5 / n. p. / 10,6 | 19,4 / 20,0 / 16,5 |
| **Âge de la victime indéterminé** |  |  |  |  |
| Viol à plusieurs | 26,5 / 21,1 / n. p. | 36,7 / 31,6 / n. p. | 22,4 / 35,5 / 36,3 | n. p. / 11,8 / n. p. |
| Viol, circ. aggravantes | 62,9 / 54,8 / 53,2 | 26,3 / 35,2 / 33,7 | 8,7 / 7,2 / 8,6 | 2,1 / 2,8 / 4,1 |
| Viol par ascendant ou autorité | 76,1 / 84,2 / n. p. | 17,2 / n. p. / n. p. | 3,7 / 3,6 / n. p. | n. p. / n. p. / n. p. |
| Viol simple et autres | 36,1 / 37,1 / n. p. | 39,7 / 38,1 / 39,8 | 13,7 / 17,5 / n. p. | 9,1 / 7,2 / n. p. |
| **Violences sur mineur (référence)** |  |  |  |  |
| Violences criminelles | 45,2 / 43,9 / 51,2 | n. p. / 36,6 / 30,2 | 32,3 / 19,5 / n. p. | n. p. / 0,0 / n. p. |

- **Réclusion** : de 47,6 à 52,1 % des condamnations pour viol sur mineur de moins de 15 ans selon l'année. Pour les autres libellés de viol, les valeurs publiées vont de 21,1 à 84,2 % : la catégorie étudiée est à l'intérieur de cette plage.
- **Sursis total** : de 16,5 à 20,0 %, contre de 2,1 à 11,8 % pour les autres libellés de viol. C'est l'écart observé le plus net.
- **D'où vient ce sursis total** : pour le viol sur mineur de moins de 15 ans, de 97,7 à 98,1 % des sursis totaux sont prononcés par des **juridictions pour mineurs**. Elles jugent les personnes mineures au moment des faits, et parfois leurs coaccusés majeurs. Ces juridictions ne représentent pourtant que de 32,0 à 34,3 % des condamnations de ce libellé. L'écart de sursis vient donc presque entièrement des condamnations prononcées par ces juridictions, où d'autres règles de peine s'appliquent.
- **Composition des groupes** : ces juridictions pèsent de 46,9 à 68,4 % pour le viol commis à plusieurs, et de 5,0 à 17,0 % pour les autres libellés de viol quand la valeur est publiée. Les libellés ne se comparent donc pas à âge d'auteur égal, et le secret statistique empêche de refaire le calcul pour les seuls majeurs.

### 4.3 Délits : comparaison au tribunal correctionnel, 2022-2024

![Peines, délits](figures/8_peines_delits.png)

| En %, 2022 / 2023 / 2024 | Prison, tout ferme | Sursis partiel | Sursis total |
| --- | ---: | ---: | ---: |
| **Victime mineure (étudié)** |  |  |  |
| Atteinte ou agression, aggravée | 19,7 / 17,8 / 17,7 | 30,9 / 36,5 / 34,4 | 47,2 / 43,3 / 45,3 |
| Atteinte sans circ. aggravante | 17,2 / n. p. / 18,8 | 14,0 / 14,3 / 19,8 | 63,4 / 72,0 / 57,0 |
| Autres atteintes aux mœurs | 15,4 / 14,2 / 15,5 | 12,2 / 14,4 / 14,5 | 63,3 / 62,3 / 60,2 |
| **Âge de la victime indéterminé** |  |  |  |
| Agression sexuelle | 16,0 / 14,9 / 14,4 | 12,2 / 12,2 / 12,5 | 65,0 / 65,7 / 66,1 |
| Agression, circ. aggravantes | 21,3 / 20,6 / 20,5 | 31,9 / 30,7 / 29,5 | 44,6 / 45,1 / 46,9 |
| Agression par ascendant ou autorité | n. p. / n. p. / 4,5 | n. p. / 27,1 / 25,4 | n. p. / 57,9 / 67,9 |
| **Violences sur mineur (référence)** |  |  |  |
| Violences, plus de 8 jours d'ITT | 5,5 / 8,7 / 9,1 | 25,4 / 23,1 / 22,1 | 63,6 / 63,5 / 60,7 |

- **Emprisonnement entièrement ferme** : de 14,2 à 19,7 % pour les trois libellés étudiés, de 4,5 à 21,3 % pour les agressions sexuelles dont l'âge de la victime est indéterminé, de 5,5 à 9,1 % pour les violences sur mineur avec plus de 8 jours d'incapacité.
- Les libellés étudiés sont à l'intérieur de la plage des agressions sexuelles, et au-dessus de celle des violences.
- Le groupe « âge indéterminé » peut contenir des victimes mineures : cette comparaison n'oppose pas mineurs et majeurs.

## 5. Durées et amendes

### 5.1 Crimes : réclusion

![Réclusion](figures/9_duree_reclusion.png)

| Durée moyenne, en mois | 2022 | 2023 | 2024 |
| --- | ---: | ---: | ---: |
| **Victime mineure (étudié)** |  |  |  |
| Viol, moins de 15 ans | 160,4 | 160,0 | 164,5 |
| **Âge de la victime indéterminé** |  |  |  |
| Viol à plusieurs | 146,6 | 139,1 | 142,9 |
| Viol, circ. aggravantes | 159,6 | 164,7 | 163,9 |
| Viol par ascendant ou autorité | 159,3 | 163,8 | 162,1 |
| Viol simple et autres | 146,5 | 139,6 | 143,6 |
| **Violences sur mineur (référence)** |  |  |  |
| Violences criminelles | 186,0 | 165,0 | 182,7 |

La durée moyenne pour viol sur mineur de moins de 15 ans va de 160,0 à 164,5 mois, contre 139,1 à 164,7 mois pour les autres libellés de viol. Elle ne porte que sur les condamnations à la réclusion, soit environ la moitié d'entre elles.

### 5.2 Délits : emprisonnement ferme ou en partie ferme

![Durée ferme, délits](figures/10_duree_ferme_delits.png)

| Durée moyenne ferme, en mois | 2022 | 2023 | 2024 |
| --- | ---: | ---: | ---: |
| **Victime mineure (étudié)** |  |  |  |
| Atteinte ou agression, aggravée | 26,3 | 26,1 | 27,4 |
| Atteinte sans circ. aggravante | 18,4 | 20,7 | 21,3 |
| Autres atteintes aux mœurs | 18,9 | 18,3 | 19,6 |
| **Âge de la victime indéterminé** |  |  |  |
| Agression sexuelle | 17,0 | 15,4 | 15,3 |
| Agression, circ. aggravantes | 24,7 | 23,0 | 23,0 |
| Agression par ascendant ou autorité | 18,8 | 22,1 | 22,8 |
| **Violences sur mineur (référence)** |  |  |  |
| Violences, plus de 8 jours d'ITT | 15,3 | 17,6 | 20,2 |

Chaque année, la durée moyenne est plus longue pour l'atteinte ou l'agression sexuelle **aggravée sur mineur** (26,3, 26,1 puis 27,4 mois) que pour l'agression sexuelle aggravée d'âge indéterminé (24,7, 23,0 puis 23,0 mois). La gravité des faits, les antécédents et l'âge des auteurs ne sont pas observés.

Ces moyennes ne se comparent pas aux médianes de la section 4.1.

### 5.3 Amendes

| Amendes fermes, délits étudiés | 2022 : nombre / montant moyen (€) | 2023 : nombre / montant moyen (€) | 2024 : nombre / montant moyen (€) |
| --- | ---: | ---: | ---: |
| Atteinte ou agression, aggravée | 25 / 2 368 | n. p. / 25 462 | 11 / 1 605 |
| Atteinte sans circ. aggravante | n. p. / 866 | n. p. / 733 | n. p. / 1 000 |
| Autres atteintes aux mœurs | 160 / 4 437 | 98 / 2 789 | 116 / 3 096 |

Les amendes sont rares et leur montant moyen varie fortement d'une année à l'autre. Avec si peu de cas, quelques montants suffisent à le déplacer : aucune évolution n'est commentée.

### 5.4 Délai entre les faits et la condamnation

| Durée moyenne, en mois | 2022 | 2023 | 2024 |
| --- | ---: | ---: | ---: |
| **Crimes : victime mineure (étudié)** |  |  |  |
| Viol, moins de 15 ans | 97,4 | 104,1 | 99,5 |
| **Crimes : âge de la victime indéterminé** |  |  |  |
| Viol à plusieurs | 63,5 | 62,2 | 60,8 |
| Viol, circ. aggravantes | 56,5 | 55,9 | 56,8 |
| Viol par ascendant ou autorité | 123,0 | 104,6 | 106,5 |
| Viol simple et autres | 59,8 | 57,1 | 55,5 |
| **Crimes : violences sur mineur (référence)** |  |  |  |
| Violences criminelles | 75,8 | 73,2 | 60,3 |
| **Délits : victime mineure (étudié)** |  |  |  |
| Atteinte ou agression, aggravée | 70,1 | 72,4 | 79,8 |
| Atteinte sans circ. aggravante | 36,7 | 34,9 | 34,3 |
| Autres atteintes aux mœurs | 34,4 | 34,0 | 32,6 |
| **Délits : âge de la victime indéterminé** |  |  |  |
| Agression sexuelle | 23,1 | 25,1 | 25,0 |
| Agression, circ. aggravantes | 27,2 | 27,8 | 28,8 |
| Agression par ascendant ou autorité | 62,3 | 60,2 | 62,0 |
| **Délits : violences sur mineur (référence)** |  |  |  |
| Violences, plus de 8 jours d'ITT | 32,7 | 34,0 | 34,8 |

Les condamnations d'une année portent donc souvent sur des faits commis plusieurs années plus tôt. C'est une raison de plus de ne pas les rapporter aux faits enregistrés la même année.

## 6. Limites

- Les faits non signalés sont invisibles.
- Les condamnations d'une année portent souvent sur des faits bien plus anciens.
- Les écarts peuvent refléter la gravité, la preuve, les antécédents ou l'âge de l'auteur, non observés ici.
- Une requalification peut faire passer une affaire d'une catégorie à une autre.
- Les définitions légales et les règles d'enregistrement ont changé au cours de la période.
- Seule l'infraction principale est retenue dans les condamnations.
- Des valeurs sont masquées par le secret statistique. Elles ne sont ni estimées ni déduites.
- Les données de condamnation 2022 à 2024 sont des éditions provisoires. Le ministère indique que 18 %, 17 % et 22 % des données ont été estimées, respectivement.

Ce que l'open data ne permet pas de dire : [docs/lacunes.md](../docs/lacunes.md). Changements de définition : `config/ruptures_series.csv`. Erreurs relevées dans les fichiers publiés : [docs/anomalies_sources.md](../docs/anomalies_sources.md).

## Sources

- SSMSI, caractéristiques des victimes et des mis en cause, 2016-2025, data.gouv.fr, Licence Ouverte 2.0.
- Ministère de la justice, SSER : Infostat Justice n° 205, version corrigée, et son tableur ; condamnations en 2022, 2023 et 2024 ; condamnations selon l'infraction principale, 1990-2023. Licence à vérifier.
