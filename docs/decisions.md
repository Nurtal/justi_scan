# Décisions

| Date | Décision | Motif | Origine |
|---|---|---|---|
| 24/12/2026 | Analyse limitée aux années et catégories couvertes | Peines avec victime mineure : 2024 seulement, et partiellement | Audit, validé |
| 24/12/2026 | Référence sexuelle : « majeur » pour l'enregistrement, « âge indéterminé » pour les condamnations | Aucun libellé de condamnation ne désigne une victime majeure | Audit 4.2, option A validée |
| 24/12/2026 | Violences graves : crimes, et délits avec plus de 8 jours d'incapacité | Fixé avant toute comparaison des peines | Audit 4.3, validé |
| 24/12/2026 | `nataff` vide | Absente de la liste NATINF ouverte | Audit 4.4, validé |
| 24/12/2026 | Ajout de `juridiction` et `type_condamnation` | Éviter de faux doublons | Audit, validé |
| 24/12/2026 | Séries longues non prolongées par 2024 | Écart inexpliqué sur les viols (1 304 en 2023, 1 892 en 2024) | Audit 4.1, validé |
| 24/12/2026 | `date_debut` et `date_fin` vides | La liste NATINF ne donne pas de dates ; l'apparition entre deux versions est notée dans `justification` | Lot B, à relire |
| 24/12/2026 | Mineur témoin (« en présence d'un mineur ») : non compté comme victime | Le libellé ne dit pas l'âge de la victime | Lot B, à relire |
| 24/12/2026 | Aucune correspondance déclarée `exacte` | Aucune table officielle ouverte ne relie les libellés publiés aux NATINF | Lot B, à relire |
| 24/12/2026 | Extracteurs commencés avant la relecture du pénaliste | Ils copient les valeurs publiées ; aucun rattachement aux catégories n'est fait | Accord explicite |
| 24/12/2026 | Champs ajoutés aux extractions : `modalite`, `famille_source`, `nature_infraction`, `colonne_source`, `valeur_publiee`, `victime_age`, tranches d'âge | Distinguer les peines, les libellés répétés, et l'âge de la victime de celui de l'auteur | Lot C, validé |
| 24/12/2026 | Statut `non_precise` pour le SSMSI | Ses métadonnées ne qualifient pas les données de provisoires ou définitives | Lot C, validé |
| 24/12/2026 | Tableaux par sexe et nationalité, et tableaux 3, 15 et 19, non extraits | Hors de la question de recherche, ou redondants | Lot C, à valider |
| 24/12/2026 | Contrôles bloquants, sauf pour les deux écarts présents dans les fichiers publiés | Toute nouvelle erreur doit arrêter le pipeline | Lot C |
| 24/12/2026 | Échantillon de 5 % tiré par source, sans afficher la valeur extraite | Couvrir chaque source ; ne pas influencer la lecture | Lot C |
| 24/12/2026 | Classeurs 2022 et 2023 extraits avec les mêmes codes que 2024 ; l'en-tête exact reste dans `colonne_source` | Même structure, orthographe variable | Lot C, à valider |
| 24/12/2026 | Tranches de quantum 2022 lues comme « quantum ferme » | Le tableau 27 ne le précise pas, mais ses tranches de 1 à 10 ans égalent la somme des tableaux 11 et 12 (ce dernier dit « ferme ») | Lot C, à valider |
| 24/12/2026 | Âge des condamnés 2022 : définition non précisée | Les tableaux 22, 24 et 27 disent « au moment des faits » en 2023 et 2024, pas en 2022 | Lot C, à valider |
| 24/12/2026 | Infostat 205 : version corrigée utilisée, édition du 24/11/2025 écartée | `AGENT.md` impose la version corrigée | Règle du projet |
| 24/12/2026 | Vérification manuelle de 5 % reportée à la base finale | Sur les extractions brutes : 4 949 valeurs, en majorité hors périmètre | Accord explicite |
| 24/12/2026 | Infostat 205 extrait du tableur associé, pas du PDF | Valeurs exactes ; le PDF sert aux définitions | Lot C |
| 24/12/2026 | Nouveau champ `periode` (« 2017-2024 »), avec `annee` nulle | La plupart des figures cumulent plusieurs années | Lot C, validé |
| 24/12/2026 | Une part porte son dénominateur dans son nom (`part_des_poursuivables`...) | Les figures enchaînent des bases différentes | Lot C, validé |
| 24/12/2026 | Champ d'Infostat 205 : France hors collectivités d'outre-mer | Encadré 1 de l'étude ; `AGENT.md` indiquait « France métropolitaine » | Lot C, validé |
| 24/12/2026 | Période contenant une année provisoire : statut `provisoire` | Encadré 1 : orientations 2024 et condamnations 2023 provisoires | Lot C, à valider |
| 24/12/2026 | Périmètre inchangé après comparaison aux 59 codes | La décision revient au pénaliste | Lot B |
| 24/12/2026 | Harmonisation commencée avant la relecture du pénaliste, en provisoire | Tout reste `a_valider` ; aucune analyse n'en est tirée | Accord explicite |
| 24/12/2026 | `faits` ne garde que les libellés rattachés à une catégorie ; le reste demeure dans les extractions | 8 129 valeurs utiles sur 98 988 | Harmonisation, à valider |
| 24/12/2026 | Aucune somme entre libellés d'une même catégorie | Des composantes sont masquées ; une somme serait un chiffre non publié | Harmonisation |
| 24/12/2026 | `repetition_de` signale un nombre déjà publié dans un autre tableau du même fichier | Éviter les doubles comptes sans supprimer de ligne | Harmonisation, à valider |
| 24/12/2026 | `victime_age` passe d'`inconnu` à `mineur` quand le libellé publié désigne un mineur | L'extraction n'interprète pas les libellés ; l'harmonisation, si | Harmonisation, à valider |
| 24/12/2026 | Deux catégories ajoutées : `viol_ou_agression_sexuelle_mineur` et `toutes_infractions` | Regroupement publié par Infostat 205 ; éléments de contexte | Harmonisation, à valider |
| 24/12/2026 | Analyse lancée avant la relecture du pénaliste, marquée provisoire sur le rapport et chaque figure | Demande explicite ; à relancer après la relecture | Accord explicite |
| 24/12/2026 | Référence des condamnations : libellés d'âge indéterminé, un par un, sans regroupement | Aucun libellé ne désigne une victime majeure | Analyse, à valider |
| 24/12/2026 | Délits comparés au tribunal correctionnel (tableau 6A), crimes toutes juridictions (tableau 6) | Écarter les auteurs mineurs quand c'est possible ; trop de valeurs masquées pour les crimes | Analyse, à valider |
| 24/12/2026 | Seuls calculs : parts et évolutions dans un même fichier ; aucune p-valeur | Comptages administratifs ; ne jamais croiser deux sources | Analyse |
| 25/12/2026 | Déductions classées en établi, probable ou impossible, dans un document séparé du rapport | Demande de l'utilisateur ; ne pas mêler indices et résultats | Analyse, à valider |
| 25/12/2026 | Somme de tranches d'âge permise seulement si toutes sont publiées | Une tranche masquée ne doit pas pouvoir être retrouvée | Analyse |
