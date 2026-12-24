"""Infostat Justice 205 (source `infostat_205`) : tableur des figures, édition corrigée.

La victime est toujours mineure. L'infraction publiée va dans `libelle_source`, l'autre
en-tête (année, orientation, peine) dans `colonne_source`. Les chiffres cumulés sur plusieurs
années ont une `periode` et pas d'`annee`. La répartition par sexe (figure 2) n'est pas reprise.
"""

import re
from pathlib import Path

from src.collect import RAW
from src.extract.commun import ligne, lire_valeur, tableau, texte
from src.extract.ods import lire_ods

FICHIER = "Figures_Infostat_Justice_205.ods"
CHAMP_INFRACTIONNEL = "Champ_infractionnel"
DEUX = "Viol ou agression sexuelle sur mineur"  # les deux infractions réunies (titres)
VIOL, AGRESSION = "Viol sur mineur", "Agression sexuelle sur mineur"
MEC = {"etape": "orientation", "unite_compte": "mis_en_cause"}
COND = {"etape": "condamnation", "unite_compte": "condamnation"}
PEINE = {"etape": "peine", "unite_compte": "condamnation"}
ENSEMBLE, MAJEUR, MINEUR = ({"auteur_age": a} for a in ("ensemble", "majeur", "mineur"))


def infraction(libelle, **champs):
    return {"libelle_source": libelle, **champs}


def tranche(texte_publie):
    return {"auteur_age": "mineur", "auteur_tranche_age": texte_publie}


def mesure(modalite, base=None, arrondi=False):
    """Effectif, ou part dont `base` nomme le dénominateur publié."""
    if base:
        return {"modalite": modalite, "indicateur": f"part_des_{base}", "unite_mesure": "pourcent"}
    return {"modalite": modalite, "indicateur": "effectif_arrondi" if arrondi else "effectif"}


def annees(colonnes, debut):
    return {c: {"annee": debut + i} for i, c in enumerate(colonnes)}


PEINES = ["reclusion_ou_emprisonnement_ferme", "emprisonnement_sursis_partiel_probatoire",
          "emprisonnement_sursis_partiel_simple", "emprisonnement_sursis_total_probatoire",
          "emprisonnement_sursis_total_simple", "autres_peines", "toutes_hors_dispense"]
PEINES_MINEURS = ["reclusion_ou_emprisonnement_ferme", "emprisonnement_sursis_partiel_simple",
                  "emprisonnement_sursis_partiel_probatoire", "emprisonnement_sursis_total_simple",
                  "emprisonnement_sursis_total_probatoire", "mesure_ou_sanction_educative",
                  "autres_peines"]
PART_PEINE = {"indicateur": "part_des_condamnations_hors_dispense", "unite_mesure": "pourcent"}
PART_COND = {"indicateur": "part_des_condamnations", "unite_mesure": "pourcent"}
MEDIANE = {"indicateur": "duree_mediane", "unite_mesure": "mois"}
P24, P23 = {"periode": "2017-2024"}, {"periode": "2017-2023"}
TROIS_AGES = {"C": tranche("Mineurs de moins de 13 ans"), "D": tranche("Mineurs de 13 ans ou plus")}

# (feuille, champs communs, {ligne: champs}, {colonne: champs}, ligne des en-têtes)
BLOCS = [
    ("F1", MEC, {5: infraction(AGRESSION), 6: infraction(AGRESSION, **MINEUR),
                 7: infraction(VIOL), 8: infraction(VIOL, **MINEUR)},
     annees("BCDEFGHI", 2017), 4),
    ("F2", MEC | P24, {4: mesure("toutes", arrondi=True),
                       5: mesure("toutes", "mis_en_cause") | MAJEUR,
                       6: mesure("toutes", "mis_en_cause") | MINEUR},
     {"B": infraction(DEUX), "C": infraction(VIOL), "D": infraction(AGRESSION)}, 3),
    ("F3", MEC | P24 | infraction(DEUX),
     {4: mesure("toutes"), 5: mesure("non_poursuivable"), 6: mesure("poursuivable"),
      7: mesure("inopportunite_des_poursuites"), 8: mesure("reponse_penale"),
      9: mesure("mesures_alternatives"), 10: mesure("poursuites")},
     {"C": MAJEUR, "D": MINEUR, "E": ENSEMBLE}, 3),
    ("F3", MEC | P24 | infraction(DEUX),
     {7: mesure("inopportunite_des_poursuites", "poursuivables"),
      8: mesure("reponse_penale", "poursuivables"),
      9: mesure("mesures_alternatives", "reponses_penales"),
      10: mesure("poursuites", "reponses_penales")},
     {"F": MAJEUR, "G": MINEUR}, 3),
    ("F4", MEC | {"modalite": "ordonnance_de_reglement"},
     {5: infraction(AGRESSION), 6: infraction(VIOL), 7: infraction(DEUX)},
     annees("BCDEFGHI", 2017), 4),
    ("F5", MEC | P24 | MAJEUR,
     {4: mesure("toutes", arrondi=True), 5: mesure("non_poursuivable", arrondi=True),
      7: mesure("infraction_insuffisamment_caracterisee", "non_poursuivables"),
      8: mesure("absence_d_infraction", "non_poursuivables"),
      9: mesure("poursuivable", arrondi=True),
      10: mesure("inopportunite_des_poursuites", "poursuivables"),
      11: mesure("reponse_penale", "poursuivables"),
      12: mesure("mesures_alternatives", "reponses_penales"),
      13: mesure("poursuites", "reponses_penales"),
      14: mesure("saisine_du_juge_d_instruction", "poursuites"),
      15: mesure("juridiction_de_jugement", "poursuites")},
     {"B": infraction(VIOL), "C": infraction(AGRESSION)}, 3),
    ("F6", COND | MAJEUR, {4 + i: {"annee": 2017 + i} for i in range(7)} | {11: P23},
     {"B": infraction(AGRESSION), "C": infraction(VIOL), "D": infraction(DEUX)}, 3),
    ("F7", PEINE | P23 | MAJEUR, {5 + i: {"modalite": p} for i, p in enumerate(PEINES)},
     {"B": infraction(VIOL), "C": infraction(AGRESSION), "D": infraction(DEUX),
      "E": infraction(VIOL, **PART_PEINE), "F": infraction(AGRESSION, **PART_PEINE),
      "G": infraction(DEUX, **PART_PEINE)}, 4),
    ("F8", MEC | P24 | MINEUR,
     {5: mesure("toutes", arrondi=True), 6: mesure("non_poursuivable", arrondi=True),
      8: mesure("infraction_insuffisamment_caracterisee", "non_poursuivables"),
      9: mesure("irresponsabilite_du_mineur", "non_poursuivables"),
      10: mesure("absence_d_infraction", "non_poursuivables"),
      11: mesure("poursuivable", arrondi=True),
      12: mesure("inopportunite_des_poursuites", "poursuivables"),
      13: mesure("reponse_penale", "poursuivables"),
      14: mesure("mesures_alternatives", "reponses_penales"),
      15: mesure("poursuites", "reponses_penales"),
      16: mesure("saisine_du_juge_d_instruction", "poursuites"),
      17: mesure("juridiction_de_jugement", "poursuites")},
     {"B": infraction(VIOL)} | {c: infraction(VIOL, **a) for c, a in TROIS_AGES.items()}
     | {"E": infraction(AGRESSION), "F": infraction(AGRESSION, **TROIS_AGES["C"]),
        "G": infraction(AGRESSION, **TROIS_AGES["D"])}, 4),
    ("F9", COND | P23, {5: MINEUR, 6: tranche("moins de 13 ans"), 7: tranche("13 à 15 ans"),
                        8: tranche("16 à 17 ans")},
     {"B": infraction(DEUX), "C": infraction(VIOL), "D": infraction(AGRESSION),
      "E": infraction(VIOL, **PART_COND), "F": infraction(AGRESSION, **PART_COND)}, 4),
    ("F10", PEINE | P23 | PART_PEINE, {5 + i: {"modalite": p} for i, p in enumerate(PEINES_MINEURS)},
     {"B": infraction(VIOL, **tranche("16 ans à 17 ans")),
      "C": infraction(AGRESSION, **tranche("16 ans à 17 ans")),
      "D": infraction(VIOL, **tranche("13 ans à 15 ans")),
      "E": infraction(AGRESSION, **tranche("13 ans à 15 ans"))}, 4),
    ("F11", PEINE | P23 | MEDIANE,
     {depart + i: infraction(lib, **age) for depart, lib in ((6, VIOL), (10, AGRESSION))
      for i, age in enumerate((MAJEUR, tranche("16 ans à 17 ans"), tranche("13 ans à 15 ans")))},
     {"B": {"modalite": "ferme_ou_partie_ferme"}, "C": {"modalite": "sursis_partiel"},
      "D": {"modalite": "sursis_total"}}, 4),
]


def statut(etape: str, annee: int | None) -> str:
    """Encadré 1 : 2024 provisoire ; casier définitif jusqu'en 2021, semi-définitif en 2022."""
    if annee is None:
        return "provisoire"  # la période contient au moins une année provisoire
    if etape == "orientation":
        return "provisoire" if annee == 2024 else "non_precise"
    return {2022: "semi_definitif", 2023: "provisoire"}.get(annee, "definitif")


def extraire(chemin: Path = RAW / FICHIER):
    classeur = lire_ods(chemin)
    lignes = []
    for feuille, communs, rangs, colonnes, entete in BLOCS:
        cellules = classeur[feuille]
        for rang, champs_ligne in rangs.items():
            titre_ligne = texte(cellules.get(f"B{rang}")) if feuille == "F3" and rang > 4 else ""
            titre_ligne = titre_ligne or texte(cellules[f"A{rang}"])
            for colonne, champs_colonne in colonnes.items():
                champs = communs | champs_ligne | champs_colonne
                titre_colonne = texte(cellules[f"{colonne}{entete}"])
                ref = f"{colonne}{rang}"
                lignes.append(ligne(
                    source_id="infostat_205", source_ref=f"{feuille}!{ref}",
                    famille_source=texte(cellules["A1"]),
                    colonne_source=f"{titre_ligne} | {titre_colonne}",
                    victime_age="mineur", champ_geo="france_hors_com",
                    statut=statut(champs["etape"], champs.get("annee")),
                    **champs, **lire_valeur(cellules.get(ref)),
                ))
    return tableau(lignes)


def lire_codes(chemin: Path = RAW / FICHIER) -> list[dict]:
    """Les 59 natures d'infraction qui définissent le champ de l'étude."""
    cellules = lire_ods(chemin)[CHAMP_INFRACTIONNEL]
    rangs = sorted(int(r[1:]) for r in cellules if re.fullmatch(r"A\d+", r) and r != "A1")
    return [{"natinf": str(cellules[f"A{r}"]), "libelle": texte(cellules[f"B{r}"]),
             "categorie_infostat": texte(cellules[f"C{r}"])} for r in rangs]
