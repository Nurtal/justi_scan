"""Classeur annuel « Les condamnations en 2024 » (source `cond_annuel`).

Tableaux non extraits, sans rapport avec la question de recherche : 3 (modes de jugement),
15 (repris en détail au 16), 19 (amendes complémentaires), 21, 23, 25, 26, 28 et 29
(sexe et nationalité des condamnés).
"""

import re
from pathlib import Path

import openpyxl

from src.collect import RAW
from src.extract.commun import identifiant, ligne, lire_valeur, tableau, texte

SOURCE = "cond_annuel"
FICHIER = "Condamnations_en_2024_en_ligne.xlsx"
ANNEE = 2024

PEINES = {
    "toutes_peines": "toutes",
    "detention_et_reclusion": "reclusion",
    "ferme": "emprisonnement_ferme",
    "avec_sursis_partiel": "emprisonnement_sursis_partiel",
    "avec_sursis_total": "emprisonnement_sursis_total",
    "ddse_peine": "ddse",
    "emprisonnement_avec_sursis_total": "emprisonnement_sursis_total",
}
TYPES = {
    "TOUTES CONDAMNATIONS": "toutes",
    "CONDAMNATIONS À INFRACTION UNIQUE": "infraction_unique",
    "CONDAMNATIONS À INFRACTIONS MULTIPLES": "infractions_multiples",
}
NATURES = {"CRIMES": "crime", "DÉLITS": "delit", "CONTRAVENTIONS DE 5E CLASSE": "contravention_5e"}


def par_juridiction(_, entete):
    code = identifiant(entete)
    # L'âge aux faits n'est pas déduit de la juridiction : voir l'audit, section 3.
    toutes = code.startswith("toutes_juridictions")
    return {"juridiction": "toutes" if code == "toutes_juridictions" else code,
            "auteur_age": "ensemble" if toutes else "inconnu"}


def par_peine(_, entete):
    code = identifiant(entete)
    return {"modalite": PEINES.get(code, code)}


def par_modalite(prefixe=""):
    def colonne(_, entete):
        code = identifiant(entete)
        if code.startswith(("tous_", "toutes_", "ensemble")):
            return {"modalite": "toutes"}
        return {"modalite": prefixe + code if prefixe else PEINES.get(code, code)}
    return colonne


def par_age(_, entete):
    ages = [int(a) for a in re.findall(r"\d+", entete)]
    if not ages:
        return {"auteur_age": "ensemble"}
    mineur = ages[-1] <= 18 and not entete.startswith("60")
    return {"auteur_age": "mineur" if mineur else "majeur", "auteur_tranche_age": texte(entete)}


def effectif_et_moyenne(modalite, indicateur, unite):
    """En-tête à deux niveaux : type de condamnation, puis nombre ou moyenne."""
    def colonne(groupe, entete):
        champs = {"type_condamnation": TYPES[groupe.upper()], "modalite": modalite}
        if "moyen" in entete:
            champs |= {"indicateur": indicateur, "unite_mesure": unite}
        return champs
    return colonne


def amendes(groupe, entete):
    suffixe = {"TOUTES CONDAMNATIONS": "", "Peine principale": "_peine_principale",
               "Peines associées": "_peine_associee"}[groupe]
    champs = {"modalite": "amende_ferme" + suffixe}
    if "moyen" in entete:
        champs |= {"indicateur": "amende_moyenne", "unite_mesure": "euro"}
    return champs


def par_role(_, entete):
    return {"modalite": {"toutes_peines": "toutes", "peine_principale": "peine_principale",
                         "peines_associees": "peine_associee",
                         "amende": "amende_associee"}[identifiant(entete)]}


def par_rang(_, entete):
    code = identifiant(entete)
    types = {"infractions_principales_uniques": "infraction_unique",
             "infractions_principales_multiples": "infractions_multiples"}
    if code in types:
        return {"modalite": "infraction_principale", "type_condamnation": types[code]}
    return {"modalite": "toutes" if code == "toutes_infractions" else "infraction_associee"}


CONDAMNATION = {"etape": "condamnation", "unite_compte": "condamnation"}
PEINE = {"etape": "peine", "unite_compte": "condamnation"}
PRONONCEE = {"etape": "peine", "unite_compte": "peine"}

# feuille : (ligne d'en-tête, champs communs, règle des colonnes, lignes = infraction ou peine)
TABLEAUX = {
    "1": (3, CONDAMNATION, par_juridiction, "infraction"),
    "2": (3, PEINE, par_juridiction, "peine"),
    "4": (3, CONDAMNATION | {"indicateur": "duree_moyenne_procedure", "unite_mesure": "mois"},
          par_juridiction, "infraction"),
    "6": (3, PEINE, par_peine, "infraction"),
    "6A": (3, PEINE | {"juridiction": "tribunal_correctionnel", "auteur_age": "inconnu"},
           par_peine, "infraction"),
    "6B": (3, PEINE | {"juridiction": "juridictions_pour_mineurs", "auteur_age": "inconnu"},
           par_peine, "infraction"),
    "7": (4, PEINE, par_modalite("reclusion_"), "infraction"),
    "8": (4, PEINE, effectif_et_moyenne("reclusion_hors_perpetuite", "duree_moyenne", "mois"),
          "infraction"),
    "9": (3, PEINE, par_modalite("emprisonnement_"), "infraction"),
    "10": (4, PEINE, par_modalite("emprisonnement_"), "infraction"),
    "11": (3, PEINE, par_modalite(), "infraction"),
    "12": (3, PEINE, par_modalite("quantum_ferme_"), "infraction"),
    "13": (4, PEINE, effectif_et_moyenne("emprisonnement_ferme_ou_partie_ferme",
                                         "duree_moyenne", "mois"), "infraction"),
    "14": (4, PRONONCEE, amendes, "infraction"),
    "16": (4, PEINE, par_modalite("substitution_"), "infraction"),
    "17": (3, {"etape": "condamnation", "unite_compte": "infraction"}, par_rang, "infraction"),
    "18": (3, PRONONCEE, par_role, "infraction"),
    "20": (3, PRONONCEE, par_modalite("complementaire_"), "infraction"),
    "22": (3, CONDAMNATION, par_age, "infraction"),
    "24": (3, PEINE, par_age, "peine"),
    "27": (3, PEINE, par_age, "peine"),
}
# Total de la feuille quand il ne porte pas sur toutes les condamnations.
CHAMP_TOTAL = {
    "7": "reclusion", "8": "reclusion_hors_perpetuite", "9": "emprisonnement",
    "10": "emprisonnement", "11": "emprisonnement", "12": "emprisonnement_ferme_ou_partie_ferme",
    "16": "substitution_ou_mesure_specifique", "20": "complementaire_toutes",
    "27": "peines_privatives_de_liberte",
}


def entetes(ws, rang: int) -> dict[int, tuple[str, str]]:
    """Colonne -> (groupe, en-tête). Le groupe d'une cellule fusionnée vaut pour la suite."""
    resultat, groupe = {}, ""
    for col in range(2, ws.max_column + 1):
        libelle = texte(ws.cell(rang, col).value)
        dessus = texte(ws.cell(rang - 1, col).value)
        groupe = dessus or groupe
        if not libelle and not dessus:
            break  # au-delà du tableau : cellules parasites
        resultat[col] = (groupe, libelle or dessus)
    return resultat


def lignes_feuille(ws, rang: int, contenu: str):
    """Parcourt les lignes du tableau : (ligne, nature, famille, libellé)."""
    nature = famille = parent = None
    for r in range(rang + 1, ws.max_row + 1):
        cellule = ws.cell(r, 1)
        libelle = texte(cellule.value)
        if not libelle or ws.cell(r, 2).value is None:
            break  # fin du tableau, avant les notes
        nature = NATURES.get(libelle.upper(), nature)
        # Le tableau 7 indente « HOMICIDES VOLONTAIRES » par erreur : les majuscules font foi.
        if not cellule.alignment.indent or libelle.isupper():
            famille = parent = libelle
        elif contenu == "peine" and not libelle.startswith("dont"):
            parent = f"{famille} > {libelle}"
        haut = libelle in (famille, texte(ws.cell(rang + 1, 1).value))
        rattachement = parent if libelle.startswith("dont") else famille
        yield r, nature, None if haut else rattachement, libelle


def modalite_peine(famille: str | None, libelle: str) -> str:
    if libelle.upper().startswith("TOUTES PEINES"):
        return "toutes"
    code = identifiant(f"{famille} {libelle}" if famille else libelle)
    code = code.replace("detention_et_reclusion", "reclusion").replace("_dont_", "_")
    code = code.replace("emprisonnement_avec_sursis", "emprisonnement_sursis")
    return PEINES.get(code, code)


def extraire(chemin: Path = RAW / FICHIER):
    classeur = openpyxl.load_workbook(chemin, data_only=True)
    lignes = []
    for feuille, (rang, communs, colonne, contenu) in TABLEAUX.items():
        ws = classeur[feuille]
        colonnes = {c: (e, colonne(g, e)) for c, (g, e) in entetes(ws, rang).items()}
        for r, nature, famille, libelle in lignes_feuille(ws, rang, contenu):
            for col, (entete, champs) in colonnes.items():
                valeurs = communs | champs
                if contenu == "peine":
                    valeurs["modalite"] = modalite_peine(famille, libelle)
                if valeurs.get("modalite") == "toutes" and feuille in CHAMP_TOTAL:
                    valeurs["modalite"] = CHAMP_TOTAL[feuille]
                lignes.append(ligne(
                    source_id=SOURCE,
                    source_ref=f"{feuille}!{ws.cell(r, col).coordinate}",
                    annee=ANNEE,
                    nature_infraction=nature,
                    famille_source=famille,
                    libelle_source=libelle,
                    colonne_source=entete,
                    champ_geo="france_hors_com",
                    statut="provisoire",
                    **valeurs,
                    **lire_valeur(ws.cell(r, col).value),
                ))
    return tableau(lignes)
