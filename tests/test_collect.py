import hashlib

import pytest

from src import collect


def source(acces="auto", **fichier):
    return [{"id": "s", "acces": acces, "fichiers": [{"nom": "a.csv", **fichier}]}]


@pytest.fixture
def distant(tmp_path):
    f = tmp_path / "distant.csv"
    f.write_bytes(b"contenu")
    return f.as_uri()


@pytest.fixture
def raw(tmp_path):
    d = tmp_path / "raw"
    d.mkdir()
    return d


def test_telecharge_et_reference(distant, raw):
    sha1 = hashlib.sha1(b"contenu").hexdigest()
    lignes, manquants = collect.collecter(source(url=distant, sha1_publie=sha1), raw, {})
    assert (raw / "a.csv").read_bytes() == b"contenu"
    assert lignes["a.csv"]["sha256"] == hashlib.sha256(b"contenu").hexdigest()
    assert manquants == []


def test_empreinte_publiee_differente_ne_laisse_aucun_fichier(distant, raw):
    with pytest.raises(collect.EmpreinteInvalide):
        collect.collecter(source(url=distant, sha1_publie="0" * 40), raw, {})
    assert list(raw.iterdir()) == []


def test_fichier_present_jamais_reecrit(distant, raw):
    (raw / "a.csv").write_bytes(b"original")
    collect.collecter(source(url=distant), raw, {})
    assert (raw / "a.csv").read_bytes() == b"original"


def test_fichier_modifie_detecte(raw):
    (raw / "a.csv").write_bytes(b"un")
    lignes, _ = collect.collecter(source(), raw, {})
    (raw / "a.csv").write_bytes(b"deux")
    with pytest.raises(collect.EmpreinteInvalide):
        collect.collecter(source(), raw, lignes)


def test_source_manuelle_jamais_telechargee(distant, raw):
    lignes, manquants = collect.collecter(source("manuel", url=distant), raw, {})
    assert lignes == {} and len(manquants) == 1
    assert list(raw.iterdir()) == []


def test_version_refusee_ni_enregistree_ni_bloquante(raw):
    (raw / "a.csv").write_bytes(b"perimee")
    sha = collect.empreinte(raw / "a.csv")
    refus = source("manuel", sha256_refuse=sha)
    lignes, manquants = collect.collecter(refus, raw, {"a.csv": {"sha256": sha}})
    assert lignes == {} and len(manquants) == 1
    (raw / "a.csv").write_bytes(b"corrigee")
    lignes, manquants = collect.collecter(refus, raw, {})
    assert "a.csv" in lignes and not manquants
