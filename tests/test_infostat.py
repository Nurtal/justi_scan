import zipfile

import polars as pl
import pytest

from src.collect import RAW
from src.comparer_infostat import comparer
from src.extract import infostat
from src.extract.ods import lire_ods

donnees_requises = pytest.mark.skipif(
    not (RAW / infostat.FICHIER).exists(), reason="data/raw/ non collecté")


def test_lire_ods_cellules_repetees(tmp_path):
    ns = "urn:oasis:names:tc:opendocument:xmlns"
    corps = (
        '<t:table-row><t:table-cell o:value-type="string"><x:p>a</x:p></t:table-cell>'
        '<t:table-cell t:number-columns-repeated="2"/>'
        '<t:table-cell o:value-type="float" o:value="1.5" t:number-columns-repeated="2"/>'
        '</t:table-row><t:table-row t:number-rows-repeated="3"><t:table-cell/></t:table-row>'
        '<t:table-row><t:table-cell o:value-type="float" o:value="7"/></t:table-row>')
    xml = (f'<r xmlns:t="{ns}:table:1.0" xmlns:o="{ns}:office:1.0" xmlns:x="{ns}:text:1.0">'
           f'<t:table t:name="F">{corps}</t:table></r>')
    with zipfile.ZipFile(tmp_path / "f.ods", "w") as z:
        z.writestr("content.xml", xml)
    assert lire_ods(tmp_path / "f.ods") == {"F": {"A1": "a", "D1": 1.5, "E1": 1.5, "A5": 7}}


@pytest.fixture(scope="module")
def df():
    return infostat.extraire()


@donnees_requises
@pytest.mark.parametrize("ref, attendu", [
    ("F1!I8", dict(valeur=5227, annee=2024, libelle_source="Viol sur mineur", auteur_age="mineur",
                   etape="orientation", statut="provisoire")),
    ("F3!G9", dict(auteur_age="mineur", modalite="mesures_alternatives", periode="2017-2024",
                   indicateur="part_des_reponses_penales", annee=None)),
    ("F5!B14", dict(valeur=98.6, auteur_age="majeur", libelle_source="Viol sur mineur",
                    modalite="saisine_du_juge_d_instruction", indicateur="part_des_poursuites")),
    ("F6!C10", dict(valeur=491, annee=2023, statut="provisoire", unite_compte="condamnation")),
    ("F7!C6", dict(valeur=3068, modalite="emprisonnement_sursis_partiel_probatoire")),
    ("F8!G17", dict(valeur=91.4, auteur_tranche_age="Mineurs de 13 ans ou plus")),
    ("F10!D9", dict(auteur_tranche_age="13 ans à 15 ans",
                    modalite="emprisonnement_sursis_total_probatoire")),
    ("F11!B6", dict(valeur=144, indicateur="duree_mediane", unite_mesure="mois",
                    auteur_age="majeur", libelle_source="Viol sur mineur")),
    ("F11!D12", dict(valeur=6, auteur_tranche_age="13 ans à 15 ans",
                     libelle_source="Agression sexuelle sur mineur")),
])
def test_cellules(df, ref, attendu):
    l = df.filter(pl.col("source_ref") == ref).row(0, named=True)
    assert {k: l[k] for k in attendu} == attendu


@donnees_requises
def test_annee_ou_periode_jamais_les_deux(df):
    assert (df["annee"].is_null() != df["periode"].is_null()).all()
    assert set(df["victime_age"]) == {"mineur"}
    assert df["valeur"].null_count() == 0


@donnees_requises
def test_59_codes():
    codes = infostat.lire_codes()
    assert len({c["natinf"] for c in codes}) == len(codes) == 59


def test_comparer():
    codes = [{"natinf": n, "libelle": "", "categorie_infostat": "Viols sur mineur"} for n in "1234"]
    perimetre = {"1": {"sous_groupe": "viol_mineur"}, "2": {"sous_groupe": "viol"},
                 "5": {"sous_groupe": "viol_mineur", "libelle": "x"}}
    lignes = comparer(codes, perimetre, {"3": {"decision": "cas_limite"}})
    assert [l["statut"] for l in lignes] == [
        "identique", "classement_different", "non_retenu", "absent_des_listes_ouvertes",
        "absent_d_infostat"]
