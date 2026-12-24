# Relecture du périmètre

Destinataire : pénaliste. Statut : **à relire**. L'extraction des données ne commence pas avant.

## Ce qui est demandé

Vérifier quelles infractions sont étudiées, et avec lesquelles on les compare. Le classement a été fait par des règles appliquées aux libellés NATINF, sans analyse juridique.

| Fichier | Contenu | Action |
|---|---|---|
| `config/perimetre.csv` | 163 codes retenus | Relire ; mettre `statut_validation` à `valide` ou `rejete` |
| `config/tri_candidats.csv` | 823 codes examinés, avec motif | Trancher les 71 lignes `cas_limite` |
| `config/correspondances.csv` | Libellés statistiques rattachés aux catégories | Relire les rattachements |

Une ligne relue n'est plus modifiée par le programme. Pour ajouter un code, ajouter une ligne `valide` dans `perimetre.csv`.

## Codes retenus

| Groupe | Sous-groupe | Codes |
|---|---|---|
| Étudié | viol sur mineur | 16 |
| | agression sexuelle sur mineur | 13 |
| | atteinte sexuelle sur mineur | 12 |
| | images à caractère pornographique de mineur | 22 |
| | sollicitation de mineur | 8 |
| | recours à la prostitution de mineur | 7 |
| | corruption de mineur | 5 |
| | proxénétisme, victime mineure | 3 |
| Référence sexuelle | viol, âge de la victime non énoncé | 26 |
| | agression sexuelle, âge non énoncé | 30 |
| | agression sexuelle, victime majeure | 2 |
| Référence violences | crimes sur mineur | 13 |
| | plus de 8 jours d'incapacité, sur mineur | 6 |

## Questions

**1. Les cas limites entrent-ils dans le périmètre ?** Par défaut, non.

| Cas | Codes |
|---|---|
| Proxénétisme sans âge de la victime | 19 |
| Instigation non suivie d'effet | 10 |
| Administration de substance nuisible à un mineur, forme grave | 7 |
| Infraction douanière visant la « mise en péril des mineurs » | 5 |
| Message violent ou pornographique accessible à un mineur | 4 |
| Recel d'images ou de biens issus de la corruption de mineur | 4 |
| Maintien de contenus par un hébergeur ou un intermédiaire | 4 |
| Violences terroristes sur mineur | 3 |
| Privation de soins ou délaissement, suivi de mort ou de mutilation | 3 |
| Traite d'un mineur | 3 |
| Harcèlement sexuel sur mineur | 2 |
| Non-dénonciation d'atteintes sur mineur | 2 |
| Meurtre ou empoisonnement d'un mineur | 2 |
| Exhibition sexuelle au préjudice d'un mineur de 15 ans | 1 |
| Outrage sexiste et sexuel sur mineur | 1 |
| Administration d'une substance à un mineur pour commettre un viol ou une agression | 1 |

**2. « Viol » sans autre précision peut-il viser un mineur dans la pratique d'enregistrement ?** Des codes propres aux mineurs existent, mais nous laissons `indetermine` faute de source. La réponse change la portée de la comparaison.

**3. Que contient « Autres atteintes aux mœurs sur mineurs » ?** Ce libellé du Casier compte 1 820 condamnations en 2024. Il pourrait regrouper pédopornographie, corruption et sollicitation. Une source officielle permettrait de préciser la correspondance.

**4. Les tortures et actes de barbarie sur mineur ont-ils leur place parmi les violences criminelles de référence ?** Ils y figurent actuellement (3 codes).

## Limites connues

- **Codes abrogés** : la comparaison de 13 listes, de juillet 2022 à octobre 2026, ne montre aucune disparition parmi les codes retenus ou en cas limite. Les codes abrogés avant juillet 2022 ne sont pas visibles. Ils manquent donc pour les condamnations portant sur des faits anciens.
- **Infostat 205** : la comparaison avec ses 59 codes n'est pas faite, le document n'étant pas encore déposé.
- **Périmètre NATINF et statistiques** : les libellés publiés regroupent plusieurs codes sans en donner la liste. Le périmètre sert à définir et à comparer, pas à recalculer les effectifs.

## Complément : ce que couvrent les libellés

L'annexe 3 du rapport sur les condamnations en 2024 (pages 37 à 45) détaille les libellés publiés. Elle ne donne pas de codes NATINF, donc aucune correspondance ne devient `exacte`. Quatre points à trancher :

| Libellé publié | L'annexe y range aussi | Question |
|---|---|---|
| Viol sur mineurs de moins de 15 ans | « Proxénétisme aggravé : victime mineure » (crime) | Garder ce libellé comme « viol sur mineur » ? |
| Autres atteintes aux mœurs sur mineurs | « Proxénétisme aggravé : victime mineure », « Excitation de mineurs à la débauche » | Le rattacher à l'exploitation sexuelle ? |
| Agression sexuelle | « Harcèlement sexuel » | Garder ce libellé dans la référence ? |
| Viol avec circonstances aggravantes | « Agression sexuelle avec blessure ou lésion », « Proxénétisme aggravé » | Même question |

## Complément : comparaison aux 59 codes du ministère

L'étude Infostat Justice n° 205 publie la liste des codes NATINF qui définissent « viol » et « agression sexuelle » sur mineur. Détail : `config/comparaison_infostat_205.csv`. Le périmètre n'a pas été modifié.

| Résultat | Codes |
|---|---|
| Retenus par le projet, avec le même classement | 29, soit tous nos codes de ces deux catégories |
| Absents des listes NATINF ouvertes (juillet 2022 à octobre 2026) | 27 |
| Classés en cas limite par le projet | 2 : 26989 et 26990, instigation non suivie d'effet |
| Classé en référence par le projet | 1 : 20557, viol avec plusieurs circonstances aggravantes |

Questions :
1. **Ajouter les 27 codes absents des listes ouvertes ?** Recommandation : oui, comme codes anciens. Les données 2017-2024 les contiennent.
2. **Retenir 26989 et 26990 ?** Recommandation : oui, pour rester comparable à l'étude.
3. **Où classer 20557 ?** Son libellé ne mentionne pas de mineur, mais l'étude le compte comme viol sur mineur. S'il change de groupe, le groupe de référence change aussi.
4. **27538** (agression sexuelle avec torture ou acte de barbarie), **5052** et **5056** (attentat à la pudeur avec violence) : l'étude les range parmi les viols. Suivre ce choix ?
