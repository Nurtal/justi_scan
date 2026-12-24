"""Périmètre des infractions (étape 1), par règles explicites sur les libellés NATINF.

Usage : python -m src.perimetre
Sorties dans config/ :
  perimetre.csv      codes retenus, schéma de la section 4 d'AGENT.md
  tri_candidats.csv  tous les codes examinés : retenu, cas_limite ou ecarte, avec motif

Une ligne dont `statut_validation` n'est plus `a_valider` a été relue par un humain :
elle est conservée telle quelle lors d'une nouvelle exécution.
"""

import csv
import re
import sys
from collections import Counter
from pathlib import Path

from src.collect import RACINE, RAW
from src.inventory import MENTION_MINEUR, lire_natinf, lire_natinf_textes, version_natinf

PERIMETRE = RACINE / "config" / "perimetre.csv"
TRI = RACINE / "config" / "tri_candidats.csv"
CHAMPS = ["natinf", "libelle", "nataff", "groupe", "sous_groupe", "victime_mineure", "nature",
          "date_debut", "date_fin", "justification", "statut_validation"]
CHAMPS_TRI = ["natinf", "libelle", "nature", "decision", "motif"]

SEXUEL = re.compile(
    r"\bVIOLS?\b|SEXUEL|PORNOGRAPH|CORRUPTION D.{1,4}MINEUR|PROXENET|PROSTITU|INCEST", re.I
)
# Le mineur est ici témoin ou auxiliaire, pas victime de l'infraction.
MINEUR_NON_VICTIME = re.compile(
    r"EN PRESENCE D'UN (AUTRE )?MINEUR|(AIDE OU ASSISTANCE) (DE|D'UN) MINEUR"
)
MINEUR = re.compile(r"\bMINEURE?S?\b")

# (motif sur le libellé, groupe, sous-groupe si victime mineure, sous-groupe sinon)
# Un sous-groupe None signifie que la règle ne retient pas le code.
RETENUS = [
    (r"^VIOL\b", "viol_mineur", "viol"),
    (r"^AGRESSION SEXUELLE\b", "agression_sexuelle_mineur", "agression_sexuelle"),
    (r"^ATTEINTE SEXUELLE\b(?!.*ANIMAL)", "atteinte_sexuelle_mineur", None),
    (r"^CORRUPTION DE MINEUR", "corruption_mineur", None),
    (r"^PROPOSITIONS SEXUELLES|^SOLLICITATION .*PORNOGRAPHIQUE"
     r"|^INCITATION .*ACTE DE NATURE SEXUELLE", "sollicitation_mineur", None),
    (r"^PROXENETISME", "proxenetisme_mineur", None),
    (r"^RECOURS .*PROSTITUTION", "recours_prostitution_mineur", None),
    (r"^(DIFFUSION|CAPTATION|TRANSMISSION|EXPORTATION|IMPORTATION|DETENTION|OFFRE|ACQUISITION"
     r"|ENREGISTREMENT|CONSULTATION)\b.*(IMAGE|REPRESENTATION).*PORNOGRAPHIQUE",
     "pedopornographie", None),
]

# Relèvent d'un choix juridique : jamais retenus sans décision du relecteur.
CAS_LIMITES = [
    (r"^INSTIGATION .*(VIOL|SEXUELLE|PROXENETISME|PROSTITUTION|CORRUPTION|PEDOPORNO).*",
     "instigation non suivie d'effet : aucun passage à l'acte"),
    (r"^RECEL .*(CORRUPTION|PORNOGRAPHIQUE)", "recel : infraction de conséquence"),
    (r"^MAINTIEN,.*PORNOGRAPHIQUE|^MAINTIEN D.*CONTENU ILLICITE",
     "obligation d'hébergeur ou d'intermédiaire, sans lien direct avec la victime"),
    (r"MORALITE PUBLIQUE \(MISE EN PERIL DES MINEURS\)",
     "infraction douanière : peut viser l'article 227-23, sans le distinguer"),
    (r"^HARCELEMENT SEXUEL SUR UN MINEUR", "harcèlement sexuel : absent de la section 4"),
    (r"^OUTRAGE SEXISTE.* MINEUR", "outrage sexiste et sexuel : absent de la section 4"),
    (r"^EXHIBITION SEXUELLE.*MINEUR", "exhibition sur mineur : absente de la section 4"),
    (r"MESSAGE VIOLENT, PORNOGRAPHIQUE", "exposition d'un mineur à un message, y compris violent"),
    (r"^ADMINISTRATION A UN MINEUR.*VIOL", "acte préparatoire à un viol ou une agression"),
    (r"^TRAITE D'ETRE HUMAIN.*MINEUR", "traite : finalité sexuelle non précisée ou connexe"),
    (r"^PROXENETISME", "proxénétisme : âge de la victime non précisé"),
    (r"^NON DENONCIATION.*SEXUELLES.*MINEUR", "non-dénonciation : auteur distinct"),
    (r"^(TERRORISME : )(VIOLENCE|TORTURE).*MINEUR", "violence grave, régime terroriste"),
    (r"^ADMINISTRATION (HABITUELLE )?DE SUBSTANCE NUISIBLE"
     r"(?!.*(N'EXCEDANT PAS 8|SANS ENTRAINER)).*MINEUR", "substance nuisible : assimilation aux violences à trancher"),
    (r"^(MEURTRE|EMPOISONNEMENT) D'UN MINEUR", "homicide : famille distincte des violences"),
    (r"^(PRIVATION DE SOINS|DELAISSEMENT).*(MORT|MUTILATION)", "atteinte grave par omission"),
]

ECARTES = [
    (r"ORIENTATION SEXUELLE", "circonstance discriminatoire, pas une infraction sexuelle"),
    (r"ANIMAL", "victime animale"),
    (r"^EXHIBITION SEXUELLE$", "exhibition, sans victime mineure énoncée"),
    (r"^VIOLENCE|^MEURTRE|^ADMINISTRATION", "hors de la définition retenue des violences graves"),
    (r"HARCELEMENT SEXUEL|OUTRAGE SEXISTE", "harcèlement ou outrage, sans victime mineure énoncée"),
    (r"PROSTITU|PROXENET", "prostitution d'autrui, sans victime mineure énoncée"),
]


def victime_mineure(libelle: str) -> str:
    """`oui` ou `non` seulement si le libellé le dit ; sinon `indetermine`."""
    reste = MINEUR_NON_VICTIME.sub("", libelle.upper())
    if MINEUR.search(reste):
        return "oui"
    if re.search(r"\bSUR UN MAJEUR\b", reste):
        return "non"
    return "indetermine"


def violence_grave(libelle: str, nature: str) -> str | None:
    """Définition validée à l'étape 0 : crimes, et délits avec plus de 8 jours d'incapacité."""
    if not re.match(r"(VIOLENCES?|TORTURE)\b", libelle):
        return None
    if nature == "Crime":
        return "violences_mineur_crime"
    if "SUPERIEURE A 8 JOURS" in libelle and "N'AYANT PAS ENTRAINE" not in libelle:
        return "violences_mineur_itt_sup_8j"
    return None


def classer(libelle: str, nature: str) -> tuple[str, str, str, str]:
    """Renvoie (decision, groupe, sous_groupe, motif)."""
    libelle = libelle.upper()
    victime = victime_mineure(libelle)
    for motif, si_mineur, sinon in RETENUS:
        if re.search(motif, libelle):
            if victime == "oui":
                return "retenu", "etude", si_mineur, "victime mineure énoncée par le libellé"
            if sinon:
                precision = ("victime majeure énoncée par le libellé" if victime == "non"
                             else "âge de la victime non énoncé par le libellé")
                return "retenu", "reference_sexuelle", sinon, precision
    if victime == "oui" and (sous_groupe := violence_grave(libelle, nature)):
        return ("retenu", "reference_violences", sous_groupe,
                "violence grave sur victime mineure (définition du 24/12/2026)")
    for regles, decision in ((CAS_LIMITES, "cas_limite"), (ECARTES, "ecarte")):
        for motif, raison in regles:
            if re.search(motif, libelle):
                return decision, "", "", raison
    return "ecarte", "", "", "hors des catégories de la section 4"


def charger_versions() -> list[tuple[str, dict, dict]]:
    chemins = sorted(RAW.glob("liste-natinf-*.csv"), key=lambda p: version_natinf(p.name))
    return [("{}-{:02d}".format(*version_natinf(p.name)), lire_natinf(p)[0], lire_natinf_textes(p))
            for p in chemins]


def construire(versions) -> tuple[list[dict], list[dict]]:
    premiere, derniere = versions[0][0], versions[-1][0]
    codes = {}
    for version, liste, textes in versions:
        for code, (nature, libelle) in liste.items():
            vu = codes.setdefault(code, {"debut": version, "libelles": set()})
            vu.update(fin=version, nature=nature, libelle=libelle, texte=textes[code])
            vu["libelles"].add(libelle)

    perimetre, tri = [], []
    for code, c in sorted(codes.items(), key=lambda x: int(x[0])):
        if not any(SEXUEL.search(l) or MENTION_MINEUR.search(l) for l in c["libelles"]):
            continue
        decision, groupe, sous_groupe, motif = classer(c["libelle"], c["nature"])
        if c["fin"] != derniere:
            motif += f" ; absent des listes après {c['fin']}"
        if c["debut"] != premiere:
            motif += f" ; absent des listes avant {c['debut']}"
        if len(c["libelles"]) > 1:
            motif += " ; libellé modifié entre versions"
        tri.append(dict(zip(CHAMPS_TRI, (code, c["libelle"], c["nature"], decision, motif))))
        if decision == "retenu":
            perimetre.append({
                "natinf": code, "libelle": c["libelle"], "nataff": "", "groupe": groupe,
                "sous_groupe": sous_groupe, "victime_mineure": victime_mineure(c["libelle"]),
                "nature": c["nature"], "date_debut": "", "date_fin": "",
                "justification": f"{motif} ; défini par {c['texte']}",
                "statut_validation": "a_valider",
            })
    return perimetre, tri


def conserver_relectures(nouvelles: list[dict], existantes: list[dict]) -> list[dict]:
    relues = {l["natinf"]: l for l in existantes if l["statut_validation"] != "a_valider"}
    fusion = {l["natinf"]: l for l in nouvelles} | relues
    return sorted(fusion.values(), key=lambda l: int(l["natinf"]))


def lire(chemin: Path) -> list[dict]:
    if not chemin.exists():
        return []
    with chemin.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def ecrire(chemin: Path, champs: list[str], lignes: list[dict]) -> None:
    with chemin.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, champs, lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)


def main() -> int:
    perimetre, tri = construire(charger_versions())
    perimetre = conserver_relectures(perimetre, lire(PERIMETRE))
    ecrire(PERIMETRE, CHAMPS, perimetre)
    ecrire(TRI, CHAMPS_TRI, tri)
    for (groupe, sous_groupe, victime), n in sorted(
        Counter((l["groupe"], l["sous_groupe"], l["victime_mineure"]) for l in perimetre).items()
    ):
        print(f"{groupe:20} {sous_groupe:30} {victime:12} {n}")
    print(dict(Counter(l["decision"] for l in tri)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
