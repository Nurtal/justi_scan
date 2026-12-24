import csv

import openpyxl
import pytest

from src import perimetre as p
from src.collect import RACINE, RAW

ANNUEL = RAW / "Condamnations_en_2024_en_ligne.xlsx"


def lire(nom):
    with (RACINE / "config" / nom).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


@pytest.mark.parametrize("libelle, attendu", [
    ("VIOL COMMIS SUR UN MINEUR DE 15 ANS", "oui"),
    ("PROXENETISME AGGRAVE : VICTIME MINEURE DE 15 ANS", "oui"),
    ("VIOL", "indetermine"),
    ("VIOL COMMIS EN PRESENCE D'UN MINEUR", "indetermine"),
    ("AGRESSION SEXUELLE INCESTUEUSE SUR UN MAJEUR VULNERABLE", "non"),
    ("VIOLENCE SUR UN MINEUR PAR UN ASCENDANT EN PRESENCE D'UN AUTRE MINEUR", "oui"),
    ("ATTEINTE SEXUELLE PAR MAJEUR SUR UN MINEUR DE 15 ANS", "oui"),
    ("AGRESSION SEXUELLE SUR UNE PERSONNE VULNERABLE", "indetermine"),
])
def test_victime_mineure_ne_devine_pas(libelle, attendu):
    assert p.victime_mineure(libelle) == attendu


@pytest.mark.parametrize("libelle, nature, decision, sous_groupe", [
    ("VIOL COMMIS EN REUNION", "Crime", "retenu", "viol"),
    ("VIOLENCE SUR UN MINEUR DE 15 ANS SUIVIE D'INCAPACITE SUPERIEURE A 8 JOURS", "Délit",
     "retenu", "violences_mineur_itt_sup_8j"),
    ("VIOLENCES HABITUELLES SUR UN MINEUR DE 15 ANS N'AYANT PAS ENTRAINE D'INCAPACITE "
     "SUPERIEURE A 8 JOURS", "Délit", "ecarte", ""),
    ("ATTEINTE SEXUELLE SUR UN ANIMAL DOMESTIQUE EN PRESENCE D'UN MINEUR", "Délit", "ecarte", ""),
    ("PROXENETISME AGGRAVE : PORT D'ARME", "Délit", "cas_limite", ""),
    ("RECEL DE BIEN PROVENANT DE LA DIFFUSION D'IMAGE D'UN MINEUR A CARACTERE PORNOGRAPHIQUE",
     "Délit", "cas_limite", ""),
])
def test_classement(libelle, nature, decision, sous_groupe):
    assert (p.classer(libelle, nature)[0], p.classer(libelle, nature)[2]) == (decision, sous_groupe)


def test_ligne_relue_conservee():
    relue = {"natinf": "7", "statut_validation": "valide", "groupe": "choix humain"}
    brute = {"natinf": "7", "statut_validation": "a_valider", "groupe": "regle"}
    assert p.conserver_relectures([brute], [relue]) == [relue]
    assert p.conserver_relectures([brute], [brute | {"groupe": "ancien"}]) == [brute]


def test_perimetre_coherent():
    lignes = lire("perimetre.csv")
    codes = [l["natinf"] for l in lignes]
    assert len(codes) == len(set(codes))
    assert {l["victime_mineure"] for l in lignes} <= {"oui", "non", "indetermine"}
    assert all(l["justification"] and l["statut_validation"] for l in lignes)
    assert all(l["victime_mineure"] == "oui" for l in lignes if l["groupe"] == "etude")
    assert {l["sous_groupe"] for l in lignes} <= {c["categorie_id"] for c in lire("categories.csv")}


def test_correspondances_coherentes():
    categories = {c["categorie_id"] for c in lire("categories.csv")}
    for l in lire("correspondances.csv"):
        assert l["qualite_correspondance"] in {"exacte", "partielle", "aucune"}
        assert (l["categorie_id"] in categories) != (l["qualite_correspondance"] == "aucune")


@pytest.mark.skipif(not ANNUEL.exists(), reason="data/raw/ non collecté")
def test_libelles_des_correspondances_existent_dans_la_source():
    wb = openpyxl.load_workbook(ANNUEL, data_only=True)
    for l in lire("correspondances.csv"):
        if l["source_id"] == "cond_annuel" and not l["source_ref"].startswith("2022:"):
            feuille, cellule = l["source_ref"].split("!")
            assert " ".join(wb[feuille][cellule].value.split()) == l["libelle_source"]
