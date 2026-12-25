import re

import polars as pl
import pytest

from src import inferer
from src.collect import RACINE


@pytest.fixture(scope="module")
def tables():
    return inferer.Tables(pl.read_parquet(inferer.FINAL / "faits.parquet"))


@pytest.fixture(scope="module")
def resultat(tables):
    return inferer.deduire(tables.faits)


def test_document_a_jour(resultat):
    assert (RACINE / "reports" / "deductions.md").read_text(encoding="utf-8") == resultat[0]


def test_vocabulaire(resultat):
    for mot in ("laxis", "sévérité", "sévère", "clémen", "différence de traitement", "impunité"):
        assert mot not in resultat[0].lower()


def test_somme_refusee_si_une_partie_est_masquee(tables):
    parties = [tables.une(2024, "22", inferer.AUTRES, auteur_tranche_age=a)
               for a in inferer.MINEURS]
    tout = tables.une(2024, "22", inferer.AUTRES, auteur_age="ensemble")
    assert any(p["valeur"] is None for p in parties)
    assert tables.part_somme("x", parties, tout) is None


def test_chiffres_recalcules(resultat, tables):
    for c in resultat[1]:
        v = [tables.base.lignes[c["fichier"], r]["valeur"] for r in c["source_ref"].split(" ; ")]
        assert None not in v
        if c["calcul"] == "publié":
            attendu = v[0]
        elif m := re.fullmatch(r"publié / (\d+)", c["calcul"]):
            attendu = v[0] / int(m[1])
        elif "(premier + second)" in c["calcul"]:
            attendu = 100 * v[0] / sum(v)
        else:
            attendu = 100 * sum(v[:-1]) / v[-1]
        assert c["valeur"] == pytest.approx(attendu, abs=1e-3), c


def test_infractions_multiples_lues_dans_le_classeur(resultat):
    c = {l["usage"]: l for l in resultat[1]}
    # Tableau 17, 2024 : 631 multiples et 144 uniques.
    assert c[f"part des condamnations à infractions multiples, {inferer.VIOL}, 2024"][
        "valeur"] == pytest.approx(100 * 631 / 775, abs=1e-3)
