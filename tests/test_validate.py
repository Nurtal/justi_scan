import polars as pl
import pytest

from src import validate
from src.collect import RAW
from src.extract.__main__ import EXTRACTEURS

donnees_requises = pytest.mark.skipif(
    not all((RAW / f).exists() for f in validate.FICHIERS.values()),
    reason="data/raw/ non collecté",
)


@pytest.fixture(scope="module")
def tables():
    return {nom: extraire() for nom, extraire in EXTRACTEURS.items()}


def modifier(tables, extraction, ref, **valeurs):
    df = tables[extraction].with_columns(
        pl.when(pl.col("source_ref") == ref).then(pl.lit(v, dtype=tables[extraction].schema[c]))
        .otherwise(pl.col(c)).alias(c) for c, v in valeurs.items())
    return tables | {extraction: df}


def nouveaux(controles):
    return {e for c in controles for e in c.inconnus}


@donnees_requises
def test_seuls_les_ecarts_documentes_subsistent(tables):
    controles = validate.controler(tables)
    assert nouveaux(controles) == set()
    assert {e for c in controles for e in c.ecarts} == validate.ECARTS_CONNUS


@donnees_requises
@pytest.mark.parametrize("extraction, ref, valeurs, controle", [
    ("cond_annuel_2024", "6!E19", {"valeur": 182.0}, "controler_relecture"),
    ("cond_annuel_2024", "6!E19", {"valeur": 182.0}, "controler_sous_totaux"),
    ("cond_annuel_2024", "6!E19", {"valeur": 182.0}, "controler_concordance"),
    ("cond_infractions", "Feuil1!AD6", {"valeur": 1.0}, "controler_sous_totaux"),
    ("ssmsi_victimes", "VICT!G73", {"valeur": 1.0}, "controler_sous_totaux"),
    ("ssmsi_mis_en_cause", "MEC!G29", {"valeur": 1.0}, "controler_sous_totaux"),
    ("infostat_205", "F6!C10", {"valeur": 490.0}, "controler_sous_totaux"),
    ("infostat_205", "F7!E5", {"valeur": 95.0}, "controler_sous_totaux"),
    ("infostat_205", "F11!B6", {"valeur": 145.0}, "controler_relecture"),
    ("ssmsi_regions", "REG!ligne 2", {"annee": 2015}, "controler_annees"),
    ("ssmsi_regions", "REG!ligne 2", {"source_ref": "REG!ligne 3"}, "controler_relecture"),
])
def test_une_erreur_injectee_est_detectee(tables, extraction, ref, valeurs, controle):
    c = getattr(validate, controle)(modifier(tables, extraction, ref, **valeurs))
    assert c.inconnus


@donnees_requises
@pytest.mark.parametrize("valeurs", [
    {"valeur": -1.0}, {"valeur": 1.5}, {"unite_mesure": "pourcent", "valeur": 101.0},
    {"source_ref": ""}, {"unite_compte": None}, {"valeur": None},
    {"motif_absence": "sans_objet"}, {"indicateur": "taux_calcule"},
])
def test_une_ligne_invalide_est_detectee(tables, valeurs):
    faux = modifier(tables, "ssmsi_regions", "REG!ligne 2", **valeurs)
    assert nouveaux(validate.controler_lignes(faux))


@donnees_requises
def test_doublon_detecte(tables):
    df = tables["cond_peines"]
    c = validate.controler_doublons(tables | {"cond_peines": pl.concat([df, df.head(1)])})
    assert len(c.inconnus) == 2


def test_total_masque_non_verifiable():
    c = validate.Controle("x")
    validate.comparer(c, "a", None, [1, 2])
    validate.comparer(c, "b", 3, [1, None])
    assert (c.verifies, c.non_verifiables, c.ecarts) == (0, 2, [])


@donnees_requises
def test_echantillon_stable_et_suffisant(tables):
    tirage = validate.tirer_echantillon(tables)
    assert tirage == validate.tirer_echantillon(tables)
    for nom, df in tables.items():
        n = sum(l["extraction"] == nom for l in tirage)
        assert n >= max(30, 0.05 * df.height)
    assert not any(l["valeur_lue"] for l in tirage)


@donnees_requises
def test_feuille_manuelle(tables, tmp_path):
    def saisie(ref, lu):
        return {c: "" for c in validate.CHAMPS_FEUILLE} | {
            "extraction": "cond_annuel_2024", "source_ref": ref, "valeur_lue": lu}

    feuille = [saisie("1!B4", "559 444"), saisie("13!E136", "24,1"), saisie("6!D20", "nc"),
               saisie("6!E19", "180"), saisie("6!D20", "0"), saisie("1!C4", "")]
    c = validate.controler_feuille(tables, feuille)
    assert (c.verifies, c.non_verifiables) == (5, 1)
    assert c.ecarts == ["cond_annuel_2024 6!E19 : lu 180", "cond_annuel_2024 6!D20 : lu 0"]

    # Une ligne remplie survit à un nouveau tirage ; une ligne vide suit le tirage.
    garde = validate.completer_feuille([saisie("1!B4", "")], feuille[:2] + feuille[5:])
    assert [(l["source_ref"], l["valeur_lue"]) for l in garde] == [
        ("1!B4", "559 444"), ("13!E136", "24,1")]

    excel = tmp_path / "f.csv"
    excel.write_text("﻿extraction;source_ref;valeur_lue\ncond_annuel_2024;13!E136;24,1\n", "utf-8")
    assert validate.lire_feuille(excel)[0]["valeur_lue"] == "24,1"
