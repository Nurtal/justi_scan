import polars as pl
import pytest

from src import harmonize, validate
from src.collect import RAW
from src.extract.__main__ import EXTRACTEURS
from src.extract.fichiers import FICHIERS

donnees_requises = pytest.mark.skipif(
    not all((RAW / f).exists() for f in FICHIERS.values()), reason="data/raw/ non collecté")


def regle(libelle, categorie="c", nature="", majorite=""):
    return {"libelle_source": libelle, "nature_source": nature, "majorite_source": majorite,
            "categorie_id": categorie}


def test_norme_rapproche_les_variantes_sans_confondre_les_seuils():
    assert harmonize.norme("CVV-Envers mineurs") == harmonize.norme("CVV - Envers mineurs")
    assert harmonize.norme("Autres atteintes aux mœurs") == harmonize.norme(
        "Autres atteintes aux moeurs")
    assert harmonize.norme("incapacité <= 8j") != harmonize.norme("incapacité > 8j")


def test_trouver():
    regles = [regle("Total", nature="aucune"), regle("Viols", "m", majorite="Mineur"),
              regle("Viols", "a", majorite="Majeur")]
    assert harmonize.trouver(regles, "Total", None, "inconnu")
    assert harmonize.trouver(regles, "Total", "crime", "inconnu") is None
    assert harmonize.trouver(regles, "Viols", None, "majeur")["categorie_id"] == "a"
    with pytest.raises(harmonize.RattachementInvalide):
        harmonize.trouver([regle("x"), regle("X")], "x", None, "inconnu")


@pytest.fixture(scope="module")
def tables():
    return {nom: extraire() for nom, extraire in EXTRACTEURS.items()}


@pytest.fixture(scope="module")
def faits(tables):
    return harmonize.harmoniser(tables)[0]


@donnees_requises
def test_libelle_du_sujet_oublie_refuse(tables):
    df = tables["cond_infractions"].with_columns(pl.lit("Viol inédit").alias("libelle_source"))
    with pytest.raises(harmonize.RattachementInvalide):
        harmonize.rattacher(df, harmonize.lire_config("correspondances.csv"))


@donnees_requises
@pytest.mark.parametrize("fichier, ref, categorie, victime, valeur", [
    ("cond_annuel_2022", "1!B16", "viol_toutes_victimes", "inconnu", 1205),
    ("cond_annuel_2023", "1!B16", "viol_toutes_victimes", "inconnu", 1304),
    ("cond_annuel_2024", "1!B19", "viol_mineur", "mineur", 775),
    ("cond_annuel_2024", "1!B18", "viol", "inconnu", 555),
    ("cond_annuel_2024", "1!B4", "toutes_infractions", "inconnu", 559444),
    ("infostat_205", "F6!C10", "viol_mineur", "mineur", 491),
    ("infostat_205", "F6!D10", "viol_ou_agression_sexuelle_mineur", "mineur", 2565),
])
def test_rattachements(faits, fichier, ref, categorie, victime, valeur):
    l = faits.filter((pl.col("fichier") == FICHIERS[fichier]) & (pl.col("source_ref") == ref))
    assert l.select("categorie_id", "victime_age", "valeur").row(0) == (categorie, victime, valeur)


@donnees_requises
def test_les_totaux_des_tableaux_de_crimes_ne_sont_pas_toutes_infractions(faits):
    crimes = faits.filter((pl.col("categorie_id") == "toutes_infractions")
                          & pl.col("source_ref").str.contains(r"^(7|8|9|10|11|12)!"))
    assert crimes.is_empty()


@donnees_requises
def test_l_age_du_mis_en_cause_ne_devient_pas_celui_de_la_victime(faits):
    mec = faits.filter(pl.col("fichier") == FICHIERS["ssmsi_mis_en_cause"])
    assert set(mec["victime_age"]) == {"inconnu"}
    assert set(mec["categorie_id"]) == {"viol_toutes_victimes",
                                        "violences_sexuelles_toutes_victimes"}


@donnees_requises
def test_repetition_renvoie_a_la_cellule_publiee(faits):
    """Emprisonnement pour viol par ascendant, 2024 : masqué en 6!D20, publié en 9!B19."""
    l = faits.filter((pl.col("fichier") == FICHIERS["cond_annuel_2024"])
                     & (pl.col("source_ref") == "6!D20")).row(0, named=True)
    assert (l["valeur"], l["repetition_de"]) == (None, "9!B19")


@donnees_requises
def test_controle_de_la_base(tables, faits):
    categories = harmonize.lire_config("categories.csv")
    controle = lambda df: validate.controler_faits(df, tables, categories).ecarts
    assert controle(faits) == []
    premier = pl.int_range(pl.len()) == 0
    for colonne, valeur in (("valeur", -1.0), ("categorie_id", "inconnue"),
                            ("repetition_de", "9!Z999")):
        faux = faits.with_columns(
            pl.when(premier).then(pl.lit(valeur)).otherwise(colonne).alias(colonne))
        assert controle(faux), colonne
    assert controle(pl.concat([faits, faits.head(1)]))
