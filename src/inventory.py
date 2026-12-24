"""Inventaire des fichiers de data/raw/ (étape 0). Décrit, n'harmonise rien.

Usage : python -m src.inventory
Sorties dans data/interim/inventaire/ :
  feuilles.csv    une ligne par feuille : dimensions, titre, marqueurs, notes
  colonnes.csv    en-têtes de colonnes des classeurs du ministère de la Justice
  libelles.csv    libellés de lignes, avec cellule et mention explicite d'un mineur
  modalites.csv   modalités des variables des bases SSMSI
  natinf.csv      une ligne par version de la liste NATINF
  natinf_mouvements.csv  codes apparus ou disparus d'une version à la suivante
"""

import csv
import io
import re
import sys
from collections import Counter
from pathlib import Path

import openpyxl
from openpyxl.utils import get_column_letter

from src.collect import RACINE, RAW, charger_sources

SORTIE = RACINE / "data" / "interim" / "inventaire"
MARQUEURS = ("nc", "<5", "so", "nd", "-", "secr.")
MOIS = {"janvier": 1, "avril": 4, "juillet": 7, "octobre": 10}
# Repérage d'une mention explicite, pas une qualification : celle-ci relève de l'étape 1.
MENTION_MINEUR = re.compile(r"\bmineure?s?\b|\b1[58] ans\b", re.I)


def texte(valeur) -> str:
    return " ".join(str(valeur).split()) if valeur is not None else ""


def est_donnee(valeur) -> bool:
    return isinstance(valeur, (int, float)) or texte(valeur) in MARQUEURS


def decrire_feuille(ws) -> dict:
    """Sépare titre, en-têtes, lignes de données et notes d'un tableau publié.

    Une ligne de données a un libellé et au moins une valeur à sa droite. Les lignes
    d'années (séries longues) sont des en-têtes, bien que numériques.
    """
    entetes, lignes, notes, marqueurs = [], [], [], Counter()
    titre = ""
    for rangee in ws.iter_rows():
        pleines = [c for c in rangee if texte(c.value)]
        if not pleines:
            continue
        libelles = [c for c in pleines if not est_donnee(c.value)]
        valeurs = [c for c in pleines if est_donnee(c.value)]
        premier = pleines[0]
        if valeurs and libelles and libelles[0].column <= 2 and libelles[0] is premier:
            lignes.append((libelles[-1] if libelles[-1].column <= 2 else premier, valeurs))
            marqueurs.update(texte(c.value) for c in valeurs if texte(c.value) in MARQUEURS)
        elif lignes:
            notes.extend(texte(c.value) for c in pleines)
        elif len(pleines) == 1 and not titre:
            titre = texte(premier.value)
        else:
            entetes.extend(pleines)
    return {
        "titre": titre,
        "entetes": entetes,
        "lignes": lignes,
        "notes": notes,
        "marqueurs": marqueurs,
    }


def decoder_natinf(octets: bytes) -> tuple[str, str]:
    """L'encodage varie selon les versions publiées : UTF-8, cp1252 ou cp850."""
    entete = octets.split(b"\n", 1)[0]
    for encodage in ("utf-8-sig", "cp1252", "cp850"):
        try:
            if entete.decode(encodage).startswith("Numéro NATINF"):
                return octets.decode(encodage), encodage
        except UnicodeDecodeError:
            continue
    raise ValueError("encodage NATINF non reconnu")


def lignes_natinf(chemin: Path) -> tuple[list[list[str]], str]:
    contenu, encodage = decoder_natinf(chemin.read_bytes())
    separateur = ";" if ";" in contenu.split("\n", 1)[0] else ","
    lignes = csv.reader(io.StringIO(contenu, newline=""), delimiter=separateur)
    return [l for l in lignes if l and l[0].strip()], encodage


def lire_natinf(chemin: Path) -> tuple[dict[str, tuple[str, str]], str, list[str]]:
    (entete, *lignes), encodage = lignes_natinf(chemin)
    codes = {l[0].strip(): (texte(l[1]), texte(l[2])) for l in lignes}
    return codes, encodage, [c for c in entete if c]


def lire_natinf_textes(chemin: Path) -> dict[str, str]:
    """Texte de définition (colonne « Définie par ») de chaque code."""
    return {l[0].strip(): texte(l[3]) for l in lignes_natinf(chemin)[0][1:]}


def version_natinf(nom: str) -> tuple[int, int]:
    mois, annee = re.search(r"natinf-([a-z]+)-?(\d{4})", nom).groups()
    return int(annee), MOIS[mois]


def ecrire(nom: str, champs: list[str], lignes: list) -> None:
    with (SORTIE / nom).open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(champs)
        w.writerows(lignes)
    print(f"{nom} : {len(lignes)} lignes")


def inventorier_justice(sources) -> None:
    feuilles, colonnes, libelles = [], [], []
    for source in sources:
        if not source["id"].startswith("cond_"):
            continue
        for fichier in source["fichiers"]:
            chemin = RAW / fichier["nom"]
            if chemin.suffix != ".xlsx" or not chemin.exists():
                continue
            for ws in openpyxl.load_workbook(chemin, data_only=True):
                d = decrire_feuille(ws)
                cle = (source["id"], fichier["nom"], ws.title)
                feuilles.append(
                    (*cle, ws.dimensions, len(d["lignes"]), d["titre"],
                     " ".join(f"{m}={n}" for m, n in sorted(d["marqueurs"].items())),
                     " | ".join(d["notes"]))
                )
                colonnes += [(*cle, c.coordinate, texte(c.value)) for c in d["entetes"]]
                for cellule, valeurs in d["lignes"]:
                    lib = texte(cellule.value)
                    libelles.append(
                        (*cle, cellule.coordinate, lib,
                         "oui" if MENTION_MINEUR.search(lib) else "non",
                         get_column_letter(valeurs[0].column), texte(valeurs[0].value))
                    )
    ecrire("feuilles.csv", ["source_id", "fichier", "feuille", "dimensions", "nb_lignes", "titre",
                            "marqueurs", "notes"], feuilles)
    ecrire("colonnes.csv", ["source_id", "fichier", "feuille", "cellule", "entete"], colonnes)
    ecrire("libelles.csv", ["source_id", "fichier", "feuille", "cellule", "libelle", "mention_mineur",
                            "premiere_colonne", "premiere_valeur"], libelles)


def inventorier_ssmsi() -> None:
    lignes = []
    for chemin in sorted(RAW.glob("donnee-nat-caract-*.xlsx")):
        ws = openpyxl.load_workbook(chemin, read_only=True, data_only=True).worksheets[0]
        donnees = ws.iter_rows(values_only=True)
        champs = next(donnees)
        comptes = {c: Counter() for c in champs if c != "nombre"}
        for ligne in donnees:
            for champ, valeur in zip(champs, ligne):
                if champ in comptes:
                    comptes[champ][texte(valeur)] += 1
        for champ, compte in comptes.items():
            lignes += [("ssmsi_caract", ws.title, champ, m, n) for m, n in sorted(compte.items())]
    for chemin in sorted(RAW.glob("donnee-reg-*.csv")):
        with chemin.open(encoding="utf-8-sig", newline="") as f:
            donnees = list(csv.DictReader(f, delimiter=";"))
        for champ in ("annee", "indicateur", "unite_de_compte"):
            compte = Counter(l[champ] for l in donnees)
            lignes += [("ssmsi_territoires", "REG", champ, m, n) for m, n in sorted(compte.items())]
    ecrire("modalites.csv", ["source_id", "table", "variable", "modalite", "nb_lignes"], lignes)


def inventorier_natinf() -> None:
    versions, mouvements, precedente = [], [], None
    for chemin in sorted(RAW.glob("liste-natinf-*.csv"), key=lambda p: version_natinf(p.name)):
        codes, encodage, colonnes = lire_natinf(chemin)
        version = "{}-{:02d}".format(*version_natinf(chemin.name))
        versions.append(
            (version, chemin.name, encodage, len(codes),
             sum(bool(MENTION_MINEUR.search(q)) for _, q in codes.values()), " | ".join(colonnes))
        )
        if precedente:
            anciens = precedente[1]
            for code in sorted(anciens.keys() ^ codes.keys(), key=int):
                nature, libelle = codes.get(code) or anciens[code]
                sens = "apparu" if code in codes else "disparu"
                mouvements.append((precedente[0], version, sens, code, nature, libelle))
        precedente = (version, codes)
    ecrire("natinf.csv", ["version", "fichier", "encodage", "nb_codes", "nb_mention_mineur",
                          "colonnes"], versions)
    ecrire("natinf_mouvements.csv", ["version_avant", "version_apres", "mouvement", "natinf",
                                     "nature", "libelle"], mouvements)


def main() -> int:
    SORTIE.mkdir(parents=True, exist_ok=True)
    inventorier_justice(charger_sources())
    inventorier_ssmsi()
    inventorier_natinf()
    return 0


if __name__ == "__main__":
    sys.exit(main())
