import openpyxl
import polars as pl
import pytest

from src.collect import RAW
from src.extract import condamnations, series, ssmsi
from src.extract.commun import identifiant, ligne, lire_valeur, tableau

donnees_requises = pytest.mark.skipif(
    not all((RAW / f).exists() for f in condamnations.FICHIERS.values()) or not (RAW / ssmsi.VICTIMES).exists(),
    reason="data/raw/ non collecté",
)


@pytest.mark.parametrize("brut, valeur, motif", [
    (0, 0.0, None),
    (74.60000000000001, 74.6, None),
    ("nc", None, "secret_statistique_5_ou_plus"),
    ("<5", None, "secret_statistique_moins_de_5"),
    ("so", None, "sans_objet"),
    (None, None, "cellule_vide"),
    ("15;3", None, "anomalie_source"),
])
def test_lire_valeur(brut, valeur, motif):
    lu = lire_valeur(brut)
    assert (lu["valeur"], lu["motif_absence"]) == (valeur, motif)


def test_identifiant_retire_notes_et_accents():
    assert identifiant("DDSE1 peine") == "ddse_peine"
    assert identifiant("Cour d'assises majeurs (1)") == "cour_d_assises_majeurs"
    assert identifiant("20 ans et plus") == "20_ans_et_plus"


def test_tableau_refuse_doublon_et_champ_inconnu():
    base = ligne(source_id="s", source_ref="1!A1", **lire_valeur(1))
    with pytest.raises(ValueError):
        tableau([base, base])
    with pytest.raises(ValueError):
        tableau([base | {"inconnu": 1}])


@pytest.mark.parametrize("entete, attendu", [
    (1990, (1990, "definitif")), ("1994 (2)", (1994, "definitif")), ("2009r", (2009, "definitif")),
    ("2022sd", (2022, "semi_definitif")), ("2023p", (2023, "provisoire")),
])
def test_lire_annee(entete, attendu):
    assert series.lire_annee(entete) == attendu


@pytest.fixture(scope="module")
def annuel():
    return condamnations.extraire(2024)


def valeur(df, ref):
    return df.filter(pl.col("source_ref") == ref).row(0, named=True)


@donnees_requises
def test_annuel_relu_cellule_par_cellule(annuel):
    classeur = openpyxl.load_workbook(RAW / condamnations.FICHIERS[2024], data_only=True)
    for l in annuel.iter_rows(named=True):
        feuille, cellule = l["source_ref"].split("!")
        brut = classeur[feuille][cellule].value
        if isinstance(brut, (int, float)):
            assert l["valeur"] == pytest.approx(brut), l["source_ref"]
        else:
            assert l["valeur"] is None and l["motif_absence"], l["source_ref"]


@donnees_requises
def test_annuel_contexte_des_cellules(annuel):
    viol = valeur(annuel, "6!E19")
    assert viol["libelle_source"] == "Viol sur mineurs de moins de 15 ans"
    assert viol["famille_source"] == "VIOLS ET AUTRES CRIMES DE NATURE SEXUELLE"
    assert (viol["nature_infraction"], viol["modalite"], viol["valeur"]) == (
        "crime", "emprisonnement_ferme", 181)
    duree = valeur(annuel, "13!E136")
    assert (duree["type_condamnation"], duree["indicateur"], duree["valeur"]) == (
        "infraction_unique", "duree_moyenne", 24.1)
    # Tableau 7 : famille mal indentée dans la source.
    assert valeur(annuel, "7!B8")["famille_source"] == "HOMICIDES VOLONTAIRES"
    # Tableau 27 : son total ne porte que sur les peines privatives de liberté.
    assert valeur(annuel, "27!B4")["modalite"] == "peines_privatives_de_liberte"


@donnees_requises
def test_series_annees_absentes_non_remplies():
    infractions = set(series.extraire_infractions()["annee"])
    peines = set(series.extraire_peines()["annee"])
    assert not infractions & {1991, 1992, 1995, 1996, 1997}
    assert not peines & {1991, 1992, 1994, 1995, 1996} and 1997 in peines


@donnees_requises
def test_ssmsi_tranches_somment_aux_mineurs():
    for df, personne in ((ssmsi.extraire_victimes(), "victime"),
                         (ssmsi.extraire_mis_en_cause(), "auteur")):
        vs = df.filter((pl.col("libelle_source") == "Violences sexuelles")
                       & (pl.col(f"{personne}_age") == "mineur"))
        tranche = pl.col(f"{personne}_tranche_age")
        total = vs.filter(tranche.is_null()).select("annee", "valeur").sort("annee")
        somme = vs.filter(tranche.is_not_null()).group_by("annee").agg(pl.col("valeur").sum())
        assert total.equals(somme.sort("annee"))
        assert total.height == 10


@donnees_requises
def test_mis_en_cause_n_enonce_jamais_l_age_de_la_victime():
    assert set(ssmsi.extraire_mis_en_cause()["victime_age"]) == {"inconnu"}


@donnees_requises
def test_les_trois_classeurs_ont_le_meme_vocabulaire():
    """Hors sanction éducative (supprimée après 2022) et amendes complémentaires (dès 2024)."""
    feuille = pl.col("source_ref").str.extract(r"^(\w+)!")
    vus = {}
    for annee in condamnations.FICHIERS:
        df = condamnations.extraire(annee).with_columns(feuille.alias("feuille"))
        vus[annee] = set(df.select("feuille", "modalite", "juridiction", "type_condamnation",
                                   "auteur_tranche_age", "indicateur").unique().rows())
    propres = {ligne[1] for annee in (2022, 2023) for ligne in vus[annee] ^ vus[2024]}
    assert propres == {"sanction_educative", "complementaire_amendes"}


@donnees_requises
@pytest.mark.parametrize("annee, ref, libelle, modalite, attendu", [
    (2022, "6!D19", "Viol sur mineurs de moins de 15 ans", "emprisonnement", 221),
    (2023, "6!D19", "Viol sur mineurs de moins de 15 ans", "emprisonnement", 243),
    (2022, "11!H3", "CRIMES", "quantum_ferme_10_ans_et_plus", 30),
    (2023, "10!B4", "DÉLITS", "emprisonnement", 247474),
    (2022, "20!B5", "Total", "complementaire_toutes", 370234),
    (2022, "27!B9", "EMPRISONNEMENT FERME", "emprisonnement_ferme_ou_partie_ferme", 116407),
])
def test_cellules_2022_2023(annee, ref, libelle, modalite, attendu):
    l = valeur(condamnations.extraire(annee), ref)
    assert (l["annee"], l["modalite"], l["valeur"]) == (annee, modalite, attendu)
    assert identifiant(l["libelle_source"]) == identifiant(libelle)
