"""Lecture d'un classeur OpenDocument (.ods) avec la bibliothèque standard."""

import zipfile
from pathlib import Path
from xml.etree import ElementTree

from openpyxl.utils import get_column_letter

T = "{urn:oasis:names:tc:opendocument:xmlns:table:1.0}"
O = "{urn:oasis:names:tc:opendocument:xmlns:office:1.0}"
X = "{urn:oasis:names:tc:opendocument:xmlns:text:1.0}"
NUMERIQUES = {"float", "percentage", "currency"}


def contenu(cellule):
    if cellule.get(f"{O}value-type") in NUMERIQUES:
        valeur = float(cellule.get(f"{O}value"))
        return int(valeur) if valeur.is_integer() else valeur
    paragraphes = ["".join(p.itertext()) for p in cellule.findall(f"{X}p")]
    return "\n".join(paragraphes).strip() or None


def lire_ods(chemin: Path) -> dict[str, dict[str, object]]:
    """Feuille -> {« B4 »: valeur}. Les cellules vides sont omises."""
    with zipfile.ZipFile(chemin) as z:
        racine = ElementTree.fromstring(z.read("content.xml"))
    classeur = {}
    for table in racine.iter(f"{T}table"):
        cellules, rang = {}, 1
        for ligne in table.iter(f"{T}table-row"):
            repete_ligne = int(ligne.get(f"{T}number-rows-repeated", 1))
            colonne, valeurs = 1, {}
            for cellule in ligne:
                if cellule.tag not in (f"{T}table-cell", f"{T}covered-table-cell"):
                    continue
                repete = int(cellule.get(f"{T}number-columns-repeated", 1))
                valeur = contenu(cellule)
                if valeur is not None:
                    for c in range(colonne, colonne + repete):
                        valeurs[c] = valeur
                colonne += repete
            if valeurs:
                for r in range(rang, rang + repete_ligne):
                    for c, v in valeurs.items():
                        cellules[f"{get_column_letter(c)}{r}"] = v
            rang += repete_ligne
        classeur[table.get(f"{T}name")] = cellules
    return classeur
