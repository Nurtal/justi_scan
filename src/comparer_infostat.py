"""Compare les 59 codes d'Infostat 205 au périmètre du projet, sans modifier celui-ci.

Usage : python -m src.comparer_infostat. Écrit config/comparaison_infostat_205.csv.
"""

import csv
import sys
from collections import Counter

from src.collect import RACINE
from src.extract.infostat import lire_codes

CONFIG = RACINE / "config"
SORTIE = CONFIG / "comparaison_infostat_205.csv"
CHAMPS = ["natinf", "libelle", "categorie_infostat", "statut", "classement_projet"]
CATEGORIES = {"viol_mineur": "Viols sur mineur",
              "agression_sexuelle_mineur": "Agression sexuelle sur mineur"}


def lire(nom: str) -> dict[str, dict]:
    with (CONFIG / nom).open(encoding="utf-8", newline="") as f:
        return {l["natinf"]: l for l in csv.DictReader(f)}


def comparer(codes: list[dict], perimetre: dict, tri: dict) -> list[dict]:
    lignes = []
    for code in codes:
        natinf = code["natinf"]
        if natinf in perimetre:
            classement = perimetre[natinf]["sous_groupe"]
            identique = CATEGORIES.get(classement) == code["categorie_infostat"]
            statut = "identique" if identique else "classement_different"
        elif natinf in tri:
            statut, classement = "non_retenu", tri[natinf]["decision"]
        else:
            statut, classement = "absent_des_listes_ouvertes", ""
        lignes.append(code | {"statut": statut, "classement_projet": classement})
    connus = {c["natinf"] for c in codes}
    for natinf, l in perimetre.items():
        if l["sous_groupe"] in CATEGORIES and natinf not in connus:
            lignes.append({"natinf": natinf, "libelle": l["libelle"], "categorie_infostat": "",
                           "statut": "absent_d_infostat", "classement_projet": l["sous_groupe"]})
    return lignes


def main() -> int:
    lignes = comparer(lire_codes(), lire("perimetre.csv"), lire("tri_candidats.csv"))
    with SORTIE.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, CHAMPS, lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)
    print(dict(Counter(l["statut"] for l in lignes)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
