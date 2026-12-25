import csv
import re

import polars as pl
import pytest

from src import analyze
from src.collect import RACINE


@pytest.fixture(scope="module")
def faits():
    return pl.read_parquet(analyze.FINAL / "faits.parquet")


@pytest.fixture(scope="module")
def resultat(faits, tmp_path_factory):
    dossier = tmp_path_factory.mktemp("reports")
    avant, analyze.REPORTS = analyze.REPORTS, dossier
    try:
        rapport, chiffres = analyze.analyser(faits)
    finally:
        analyze.REPORTS = avant
    return rapport, chiffres, dossier


def test_rapport_publie_a_jour(resultat):
    rapport, _, dossier = resultat
    assert (RACINE / "reports" / "rapport.md").read_text(encoding="utf-8") == rapport
    for chemin in re.findall(r"\]\((figures/[^)]+)\)", rapport):
        assert (dossier / chemin).exists()


def test_resume_publie_a_jour(resultat):
    publie = (RACINE / "reports" / "resume.md").read_text(encoding="utf-8")
    assert publie == analyze.resumer(resultat[1])


def test_vocabulaire_interdit(resultat):
    texte = (resultat[0] + analyze.resumer(resultat[1])).lower()
    for mot in ("laxis", "sévérité", "sévère", "clémen", "différence de traitement",
                "pédocriminalité", "impunité", "grâce à la loi"):
        assert mot not in texte


def test_chaque_chiffre_trace_dans_un_seul_fichier(resultat, faits):
    connus = {(l["fichier"], l["source_ref"]): l["valeur"] for l in faits.iter_rows(named=True)}
    for c in resultat[1]:
        v = [connus[c["fichier"], r] for r in c["source_ref"].split(" ; ")]
        attendu = (v[0] if c["calcul"] == "publié" else 100 * v[0] / v[1]
                   if c["calcul"].startswith("part") else 100 * (v[1] / v[0] - 1))
        assert c["valeur"] == pytest.approx(attendu, abs=1e-3), c


def test_valeurs_lues_dans_les_classeurs(resultat):
    valeurs = {c["usage"]: c for c in resultat[1]}
    assert valeurs["condamnations, Viol, moins de 15 ans, 2024"]["source_ref"] == "1!B19"
    assert valeurs["condamnations, Viol, moins de 15 ans, 2024"]["valeur"] == 775
    assert valeurs["Infostat 205, F7!E5"]["valeur"] == pytest.approx(94.3, abs=0.05)


def test_valeur_masquee_ne_donne_pas_de_part(faits):
    base = analyze.Base(faits)
    masque = next(l for l in base.lignes.values() if l["valeur"] is None)
    plein = next(l for l in base.lignes.values()
                 if l["fichier"] == masque["fichier"] and l["valeur"])
    assert base.part("x", masque, plein) is None and base.part("x", plein, masque) is None
    assert not base.citations


def test_deux_fichiers_jamais_combines(faits):
    base = analyze.Base(faits)
    a, b = (base.cherche(an, "1", "Viol simple et autres") for an in (2023, 2024))
    assert a["valeur"] and b["valeur"]
    with pytest.raises(ValueError):
        base.part("x", a, b)


def test_phrase_fausse_arrete():
    with pytest.raises(analyze.PhraseFausse):
        analyze.verifier(False, "phrase")
