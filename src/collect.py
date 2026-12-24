"""Collecte des sources : télécharge l'open data accessible, contrôle les empreintes.

Un fichier déjà présent dans data/raw/ n'est jamais réécrit. Les sources « manuel »
ne sont jamais téléchargées : elles sont listées pour dépôt par un humain.

Usage : python -m src.collect [--hors-ligne]
"""

import csv
import hashlib
import sys
import urllib.request
from datetime import date, datetime
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parent.parent
RAW = RACINE / "data" / "raw"
SOURCES = RACINE / "config" / "sources.yaml"
EMPREINTES = RACINE / "config" / "empreintes.csv"
CHAMPS = ["source_id", "fichier", "sha256", "octets", "date_recuperation", "mode"]


class EmpreinteInvalide(Exception):
    """Le contenu ne correspond pas à l'empreinte attendue."""


def charger_sources(chemin: Path = SOURCES) -> list[dict]:
    return yaml.safe_load(chemin.read_text(encoding="utf-8"))["sources"]


def empreinte(chemin: Path, algo: str = "sha256") -> str:
    with chemin.open("rb") as f:
        return hashlib.file_digest(f, algo).hexdigest()


def lire_empreintes(chemin: Path = EMPREINTES) -> dict[str, dict]:
    if not chemin.exists():
        return {}
    with chemin.open(encoding="utf-8", newline="") as f:
        return {ligne["fichier"]: ligne for ligne in csv.DictReader(f)}


def ecrire_empreintes(lignes: dict[str, dict], chemin: Path = EMPREINTES) -> None:
    with chemin.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, CHAMPS, lineterminator="\n")
        w.writeheader()
        w.writerows(sorted(lignes.values(), key=lambda l: (l["source_id"], l["fichier"])))


def telecharger(url: str, cible: Path, sha1_publie: str | None = None) -> None:
    """Télécharge vers un fichier temporaire, puis le met en place s'il est conforme."""
    if cible.exists():
        raise FileExistsError(cible)
    temporaire = cible.with_name(cible.name + ".part")
    try:
        with urllib.request.urlopen(url, timeout=120) as r, temporaire.open("wb") as f:
            while bloc := r.read(1 << 20):
                f.write(bloc)
        if sha1_publie and empreinte(temporaire, "sha1") != sha1_publie:
            raise EmpreinteInvalide(f"{cible.name} : SHA-1 différent de celui publié")
        temporaire.rename(cible)
    finally:
        temporaire.unlink(missing_ok=True)


def collecter(sources, raw: Path, connues: dict[str, dict], hors_ligne: bool = False):
    """Renvoie (empreintes à jour, fichiers manquants). Lève si un fichier a changé."""
    lignes, manquants = dict(connues), []
    for source in sources:
        for fichier in source["fichiers"]:
            chemin = raw / fichier["nom"]
            if not chemin.exists():
                if source["acces"] != "auto" or hors_ligne:
                    manquants.append((source, fichier))
                    continue
                print(f"téléchargement : {fichier['nom']}")
                telecharger(fichier["url"], chemin, fichier.get("sha1_publie"))
            sha = empreinte(chemin)
            if sha == fichier.get("sha256_refuse"):
                # Version connue pour être périmée : ni utilisée, ni enregistrée.
                manquants.append((source, fichier))
                lignes.pop(fichier["nom"], None)
                continue
            ancienne = connues.get(fichier["nom"])
            if ancienne:
                if ancienne["sha256"] != sha:
                    raise EmpreinteInvalide(f"{fichier['nom']} a changé dans data/raw/")
                continue
            # Dépôt manuel : la date de modification est la seule trace du dépôt.
            jour = (
                date.today()
                if source["acces"] == "auto"
                else datetime.fromtimestamp(chemin.stat().st_mtime).date()
            )
            lignes[fichier["nom"]] = {
                "source_id": source["id"],
                "fichier": fichier["nom"],
                "sha256": sha,
                "octets": chemin.stat().st_size,
                "date_recuperation": jour.isoformat(),
                "mode": source["acces"],
            }
    return lignes, manquants


def main() -> int:
    sources = charger_sources()
    RAW.mkdir(parents=True, exist_ok=True)
    lignes, manquants = collecter(
        sources, RAW, lire_empreintes(), hors_ligne="--hors-ligne" in sys.argv[1:]
    )
    ecrire_empreintes(lignes)
    print(f"{len(lignes)} fichiers référencés dans {EMPREINTES.relative_to(RACINE)}")

    declares = {f["nom"] for s in sources for f in s["fichiers"]}
    for chemin in sorted(RAW.iterdir()):
        if chemin.name not in declares:
            print(f"NON DÉCLARÉ dans sources.yaml : {chemin.name}")
    for source, fichier in manquants:
        print(f"MANQUANT ({source['acces']}) : {fichier['nom']}\n    {fichier['url']}")
        if "motif_refus" in fichier and (RAW / fichier["nom"]).exists():
            print(f"    fichier présent mais refusé : {fichier['motif_refus']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
