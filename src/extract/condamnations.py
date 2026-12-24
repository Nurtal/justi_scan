"""Classeurs annuels « Les condamnations en N », éditions provisoires (source `cond_annuel`).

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
FICHIERS = {
    2022: "Condamnations_2022P_en_ligne_vf_corr_DP.xlsx",
    2023: "Condamnations_en_2023P_en_ligne_corr_DP.xlsx",
    2024: "Condamnations_en_2024_en_ligne.xlsx",
}
# Ligne d'en-tête quand elle diffère de celle de 2024 (voir TABLEAUX).
RANGS = {2022: {"10": 3, "11": 2, "20": 4}, 2023: {"10": 3, "11": 2}}

PEINES = {
    "toutes_peines": "toutes",
    "detention_et_reclusion": "reclusion",
    "ferme": "emprisonnement_ferme",
    "avec_sursis_partiel": "emprisonnement_sursis_partiel",
    "avec_sursis_total": "emprisonnement_sursis_total",
    "ddse_peine": "ddse",
    "emprisonnement_avec_sursis_total": "emprisonnement_sursis_total",
}
# Variantes d'écriture d'une année à l'autre -> code de 2024. L'en-tête exact publié reste
# dans `colonne_source`.
VARIANTES = {
    "emprisonne_ment": "emprisonnement",
    "emprison_nement": "emprisonnement",
    "interdic_territoire_francais": "interdiction_du_territoire_francais",
    "interdic_permis_conduire": "interdiction_permis_conduire",
    "ensemble_emprisonnement": "emprisonnement",
}
# Tableau 11 en 2022 et 2023 : tranches sans la mention « quantum ferme ».
TRANCHES = re.compile(r"(de_)?(moins_de_)?\d+_ans?_|de_moins_de_1_an")
TYPES = {
    "TOUTES CONDAMNATIONS": "toutes",
    "CONDAMNATIONS À INFRACTION UNIQUE": "infraction_unique",
    "CONDAMNATIONS À INFRACTIONS MULTIPLES": "infractions_multiples",
}
NATURES = [("crimes", "crime"), ("delits", "delit"),
           (r"contraventions_(de_)?5e(me)?_classe", "contravention_5e")]


def par_juridiction(_, entete):
    code = identifiant(entete)
    # L'âge aux faits n'est pas déduit de la juridiction : voir l'audit, section 3.
    toutes = code.startswith("toutes_juridictions")
    return {"juridiction": "toutes" if code == "toutes_juridictions" else code,
            "auteur_age": "ensemble" if toutes else "inconnu"}


def code_colonne(entete):
    code = identifiant(entete)
    return VARIANTES.get(code, code)


def par_quantum_crime(_, entete):
    code = code_colonne(entete)
    if code.startswith("tous_"):
        return {"modalite": "toutes"}
    if code == "emprisonnement_avec_sursis":
        code = "emprisonnement_sursis_total"
    if TRANCHES.match(code):
        code = f"quantum_ferme_{code}"
    return {"modalite": PEINES.get(code, code)}


def par_peine(_, entete):
    code = code_colonne(entete)
    return {"modalite": PEINES.get(code, code)}


def par_modalite(prefixe=""):
    def colonne(_, entete):
        code = code_colonne(entete)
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
    suffixe = {"toutes_condamnations": "", "peine_principale": "_peine_principale",
               "peines_associees": "_peine_associee"}[identifiant(groupe)]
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
    "11": (3, PEINE, par_quantum_crime, "infraction"),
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
# Tableaux limités à une nature : leur ligne « Total » ne le rappelle pas toujours.
NATURE_FEUILLE = {"7": "crime", "8": "crime", "9": "crime", "11": "crime",
                  "10": "delit", "12": "delit"}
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


def lire_nature(libelle: str) -> str | None:
    """Nature annoncée par un intertitre (« CRIMES », « DÉLITS »...), sinon None."""
    code = identifiant(libelle)
    return next((n for motif, n in NATURES if re.fullmatch(motif, code)), None)


def lignes_feuille(ws, rang: int, contenu: str):
    """Parcourt les lignes du tableau : (ligne, nature, famille, libellé)."""
    nature = famille = parent = None
    for r in range(rang + 1, ws.max_row + 1):
        cellule = ws.cell(r, 1)
        libelle = texte(cellule.value)
        if not libelle or ws.cell(r, 2).value is None:
            break  # fin du tableau, avant les notes
        nature = lire_nature(libelle) or nature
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


def extraire(annee: int, raw: Path = RAW):
    classeur = openpyxl.load_workbook(raw / FICHIERS[annee], data_only=True)
    lignes = []
    for feuille, (rang, communs, colonne, contenu) in TABLEAUX.items():
        rang = RANGS.get(annee, {}).get(feuille, rang)
        ws = classeur[feuille]
        colonnes = {c: (e, colonne(g, e)) for c, (g, e) in entetes(ws, rang).items()}
        for r, nature, famille, libelle in lignes_feuille(ws, rang, contenu):
            for col, (entete, champs) in colonnes.items():
                valeurs = communs | champs
                if contenu == "peine":
                    valeurs["modalite"] = modalite_peine(famille, libelle)
                    if feuille == "27":  # « ferme » en 2022, « ferme ou partie ferme » ensuite
                        valeurs["modalite"] = re.sub(r"^emprisonnement_ferme(?!_ou_)",
                                                     "emprisonnement_ferme_ou_partie_ferme",
                                                     valeurs["modalite"])
                if valeurs.get("modalite") == "toutes" and feuille in CHAMP_TOTAL:
                    valeurs["modalite"] = CHAMP_TOTAL[feuille]
                lignes.append(ligne(
                    source_id=SOURCE,
                    source_ref=f"{feuille}!{ws.cell(r, col).coordinate}",
                    annee=annee,
                    nature_infraction=nature or NATURE_FEUILLE.get(feuille),
                    famille_source=famille,
                    libelle_source=libelle,
                    colonne_source=entete,
                    champ_geo="france_hors_com",
                    statut="provisoire",
                    **valeurs,
                    **lire_valeur(ws.cell(r, col).value),
                ))
    return tableau(lignes)
