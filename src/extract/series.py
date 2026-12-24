"""Séries longues 1990-2023 (sources `cond_infractions` et `cond_peines`)."""

import re
from pathlib import Path

import openpyxl

from src.collect import RAW
from src.extract.commun import identifiant, ligne, lire_valeur, tableau, texte

INFRACTIONS = "Stat_condamnations_infractions_1990_2023_vf.xlsx"
PEINES = "Stat_condamnations_peine_1990_2023_vf.xlsx"
# `r` (révisé) reste définitif ; la source ne qualifie pas les autres années.
STATUTS = {"p": "provisoire", "sd": "semi_definitif", "r": "definitif", None: "definitif"}
MODALITES = {
    "total": "toutes",
    "reclusion_criminelle": "reclusion",
    "peine_d_emprisonnement": "emprisonnement",
    "emprisonnement_avec_sursis_partiel": "emprisonnement_sursis_partiel",
    "emprisonnement_avec_sursis_total": "emprisonnement_sursis_total",
    "peine_d_amende": "amende",
    "ddse_depuis_le_24_mars_2020": "ddse",
    "contrainte_penale_jusqu_au_23_mars_2020": "contrainte_penale",
}


def lire_annee(entete) -> tuple[int, str]:
    trouve = re.fullmatch(r"(\d{4})\s*(sd|p|r)?\s*(?:\(\d\))?", texte(entete))
    if not trouve:
        raise ValueError(f"année illisible : {entete!r}")
    return int(trouve[1]), STATUTS[trouve[2]]


def champ_geo(annee: int) -> str:
    return "france_entiere" if annee <= 2017 else "france_hors_com"


def extraire_feuille(chemin: Path, source_id: str, rang: int, etape: str):
    ws = openpyxl.load_workbook(chemin, data_only=True).active
    annees = {c.column: (texte(c.value), *lire_annee(c.value))
              for c in ws[rang] if c.value is not None}
    lignes, famille = [], None
    for r in range(rang + 1, ws.max_row + 1):
        brut = ws.cell(r, 1).value
        libelle = texte(brut)
        if not libelle:
            break  # ligne vide avant les notes
        enfant = str(brut).startswith("\xa0") or libelle.startswith("dont")
        if not enfant:
            famille = libelle
        if ws.cell(r, 2).value is None:
            continue  # intertitre « dont : »
        for col, (entete, annee, statut) in annees.items():
            cellule = ws.cell(r, col)
            code = identifiant(libelle)
            lignes.append(ligne(
                source_id=source_id,
                source_ref=f"{ws.title}!{cellule.coordinate}",
                annee=annee,
                etape=etape,
                unite_compte="condamnation",
                famille_source=famille if enfant else None,
                libelle_source=libelle,
                colonne_source=entete,
                modalite=MODALITES.get(code, code) if etape == "peine" else "toutes",
                champ_geo=champ_geo(annee),
                statut=statut,
                **lire_valeur(cellule.value),
            ))
    return tableau(lignes)


def extraire_infractions(chemin: Path = RAW / INFRACTIONS):
    return extraire_feuille(chemin, "cond_infractions", 4, "condamnation")


def extraire_peines(chemin: Path = RAW / PEINES):
    return extraire_feuille(chemin, "cond_peines", 3, "peine")
