import openpyxl
import pytest

from src.collect import RAW, empreinte, lire_empreintes
from src.inventory import MENTION_MINEUR, decoder_natinf, decrire_feuille, texte, version_natinf

ANNUEL = RAW / "Condamnations_en_2024_en_ligne.xlsx"
donnees_requises = pytest.mark.skipif(not ANNUEL.exists(), reason="data/raw/ non collecté")


@pytest.mark.parametrize("encodage", ["utf-8-sig", "cp1252", "cp850"])
def test_encodages_natinf(encodage):
    contenu = "Numéro NATINF;Nature\r\n7;Délit"
    assert decoder_natinf(contenu.encode(encodage)) == (contenu, encodage)


def test_versions_natinf_triees():
    noms = ["liste-natinf-octobre2026.csv", "liste-natinf-avril-2024.csv", "liste-natinf-avril2023.csv"]
    assert sorted(map(version_natinf, noms)) == [(2023, 4), (2024, 4), (2026, 10)]


def test_mention_mineur():
    assert MENTION_MINEUR.search("Viol sur mineurs de moins de 15 ans")
    assert MENTION_MINEUR.search("VIOL SUR MINEUR DE 15 ANS")
    assert not MENTION_MINEUR.search("Viol par ascendant ou personne ayant autorité")


def test_marqueurs_de_secret_sont_des_donnees():
    ws = openpyxl.Workbook().active
    for ligne in (["Tableau"], [None, "Total", "Ferme"], ["Viol", "nc", "<5"], ["Source : x"]):
        ws.append(ligne)
    d = decrire_feuille(ws)
    assert d["titre"] == "Tableau"
    assert [texte(c.value) for c in d["entetes"]] == ["Total", "Ferme"]
    assert d["marqueurs"] == {"nc": 1, "<5": 1}
    assert d["notes"] == ["Source : x"]


@donnees_requises
def test_valeurs_relues_dans_le_classeur_2024():
    wb = openpyxl.load_workbook(ANNUEL, data_only=True)
    assert (wb["1"]["A19"].value.strip(), wb["1"]["B19"].value) == (
        "Viol sur mineurs de moins de 15 ans", 775)
    assert wb["6"]["E135"].value == 347
    # Ferme + sursis partiel + sursis total = emprisonnement
    assert sum(wb["6"][c].value for c in ("E135", "F135", "G135")) == wb["6"]["D135"].value
    # Juridictions pour mineurs : tableaux 1 et 6B concordants
    assert sum(wb["1"][c].value for c in ("I19", "J19", "K19", "L19")) == wb["6B"]["B19"].value


@donnees_requises
def test_raw_conforme_aux_empreintes():
    for nom, ligne in lire_empreintes().items():
        assert empreinte(RAW / nom) == ligne["sha256"], nom
