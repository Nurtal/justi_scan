"""Délinquance enregistrée (sources `ssmsi_caract` et `ssmsi_territoires`).

Seuls les indicateurs d'atteintes aux personnes sont extraits : leur unité de compte est la
victime ou le mis en cause, sans ambiguïté. Les ventilations par sexe et par nationalité,
hors de la question de recherche, ne sont pas reprises.
"""

import csv
from pathlib import Path

import openpyxl

from src.collect import RAW
from src.extract.commun import ligne, lire_valeur, tableau, texte

VICTIMES = "donnee-nat-caract-victimes-data.gouv-2025-produit-le-29012026.xlsx"
MIS_EN_CAUSE = "donnee-nat-caract-mec-data.gouv-2025-produit-le-29012026.xlsx"
REGIONS = "donnee-reg-data.gouv-2025-geographie2026-produit-le2026-06-25.csv"
PREFIXES = ("Homicides", "Tentatives d'homicide", "Violences", "Viols")
COMMUNS = {"etape": "enregistrement", "statut": "non_precise"}


def extraire_caracteristiques(chemin: Path, feuille: str, unite: str, personne: str):
    ws = openpyxl.load_workbook(chemin, read_only=True, data_only=True)[feuille]
    rangees = ws.iter_rows(values_only=True)
    champs = next(rangees)
    colonne = "ABCDEFGH"[champs.index("nombre")]
    lignes = []
    for numero, valeurs in enumerate(rangees, start=2):
        l = dict(zip(champs, valeurs))
        age, majorite = texte(l["age"]), l["majorite"]
        if not l["indicateur"].startswith(PREFIXES):
            continue
        if l["sexe"] != "Ensemble" or l["nationalite"] != "Ensemble":
            continue
        if age != "Ensemble" and majorite == "Ensemble":
            continue  # même valeur que la ligne « Mineur » ou « Majeur » de cette tranche
        ages = {f"{personne}_age": majorite.lower(),
                f"{personne}_tranche_age": None if age == "Ensemble" else age}
        if personne == "victime":
            ages["auteur_age"] = "inconnu"
        lignes.append(ligne(
            source_id="ssmsi_caract",
            source_ref=f"{feuille}!{colonne}{numero}",
            annee=int(l["annee"]),
            unite_compte=unite,
            libelle_source=l["indicateur"],
            colonne_source="nombre",
            champ_geo="france_hors_com",
            **ages,
            **COMMUNS,
            **lire_valeur(l["nombre"]),
        ))
    return tableau(lignes)


def extraire_regions(chemin: Path = RAW / REGIONS):
    lignes = []
    with chemin.open(encoding="utf-8-sig", newline="") as f:
        for numero, l in enumerate(csv.DictReader(f, delimiter=";"), start=2):
            if not l["indicateur"].startswith(PREFIXES):
                continue
            if l["unite_de_compte"] != "Victime":
                raise ValueError(f"unité inattendue ligne {numero} : {l['unite_de_compte']}")
            nombre = l["nombre"]
            lignes.append(ligne(
                source_id="ssmsi_territoires",
                source_ref=f"REG!ligne {numero}",
                annee=int(l["annee"]),
                unite_compte="victime",
                libelle_source=l["indicateur"],
                colonne_source="nombre",
                champ_geo=f"region_{l['Code_region']}",
                auteur_age="inconnu",
                **COMMUNS,
                **lire_valeur(int(nombre) if nombre.isdigit() else nombre),
            ))
    return tableau(lignes)


def extraire_victimes(chemin: Path = RAW / VICTIMES):
    return extraire_caracteristiques(chemin, "VICT", "victime", "victime")


def extraire_mis_en_cause(chemin: Path = RAW / MIS_EN_CAUSE):
    return extraire_caracteristiques(chemin, "MEC", "mis_en_cause", "auteur")
