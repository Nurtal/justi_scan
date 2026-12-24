"""Contrôles de la section 8 d'AGENT.md, appliqués aux extractions et à la base harmonisée.

Usage : python -m src.validate
Écrit docs/controles.md. Code de sortie 1 si un écart n'est pas déjà documenté.
La vérification manuelle de 5 % (tirer_echantillon, completer_feuille, controler_feuille)
sera branchée sur la base finale, limitée au périmètre : voir docs/decisions.md.
"""

import csv
import hashlib
import math
import sys
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path

import openpyxl
import polars as pl

from src.collect import RACINE, RAW, empreinte, lire_empreintes
from src.extract import condamnations
from src.extract.commun import SCHEMA, lire_valeur
from src.extract.fichiers import FICHIERS, charger
from src.extract.ods import lire_ods

FAITS = RACINE / "data" / "final" / "faits.parquet"
RAPPORT = RACINE / "docs" / "controles.md"
FEUILLE = RACINE / "reports" / "verification_manuelle.csv"
# Écarts présents dans les fichiers publiés : docs/anomalies_sources.md.
ECARTS_CONNUS = {
    "cond_annuel_2024 16!B33 : total 98623, somme 98627",
    "cond_peines 2017 : total 555203, somme 555201",
    # Fraction publiée dans une colonne de pourcentages (1 condamnation sur 2 677).
    "infostat_205 F7!E10 : part 0.0004, recalculée 0.0374",
    # Deux lignes de même libellé dans le tableau 16.
    "cond_annuel_2022 16!B215 / 16!B216", "cond_annuel_2022 16!J215 / 16!J216",
    "cond_annuel_2023 16!B216 / 16!B217", "cond_annuel_2023 16!G216 / 16!G217",
    "cond_annuel_2023 16!J216 / 16!J217",
    # Le tableau 6 de 2023 n'a pas de ligne « Terrorisme » : sa ligne « autres » l'inclut.
    "cond_annuel_2023 11!B28 / 6!D29 / 9!B29",
}
VOCABULAIRE = {
    "etape": {"enregistrement", "orientation", "condamnation", "peine"},
    "unite_compte": {"victime", "mis_en_cause", "condamnation", "infraction", "peine"},
    "auteur_age": {"majeur", "mineur", "ensemble", "inconnu"},
    "victime_age": {"majeur", "mineur", "ensemble", "inconnu"},
    "type_condamnation": {"toutes", "infraction_unique", "infractions_multiples"},
    "statut": {"definitif", "semi_definitif", "provisoire", "non_precise"},
    "unite_mesure": {"nombre", "pourcent", "mois", "euro"},
    # Indicateurs publiés tels quels ; aucun n'est calculé par le projet.
    "indicateur": {"effectif", "effectif_arrondi", "duree_moyenne", "duree_mediane",
                   "duree_moyenne_procedure", "amende_moyenne", "part_des_mis_en_cause",
                   "part_des_poursuivables", "part_des_non_poursuivables",
                   "part_des_reponses_penales", "part_des_poursuites", "part_des_condamnations",
                   "part_des_condamnations_hors_dispense"},
}
ANNEES = {
    **{f"cond_annuel_{a}": {a} for a in condamnations.FICHIERS},
    "cond_infractions": set(range(1990, 2024)) - {1991, 1992, 1995, 1996, 1997},
    "cond_peines": set(range(1990, 2024)) - {1991, 1992, 1994, 1995, 1996},
    "infostat_205": {None, *range(2017, 2025)},  # None : valeurs cumulées, voir `periode`
    "ssmsi_victimes": set(range(2016, 2026)),
    "ssmsi_mis_en_cause": set(range(2016, 2026)),
    "ssmsi_regions": set(range(2016, 2026)),
}
CLE = ["source_id", "source_ref", "annee", "periode", "libelle_source", "auteur_age", "auteur_tranche_age",
       "victime_age", "victime_tranche_age", "indicateur", "juridiction", "type_condamnation",
       "modalite"]
# Feuille du classeur 2024 -> colonne du total, colonnes qui le composent.
COLONNES_SOMMEES = {
    "1": ("C", "DEFHIJKL"), "6": ("D", "EFG"), "6A": ("C", "DEF"), "6B": ("D", "EFG"),
    "16": ("B", "CDEFGHIJKL"), "17": ("B", "CDE"), "22": ("B", "CDEFGHIJK"),
}
PEINES_PRINCIPALES = ["reclusion", "emprisonnement", "amende", "ddse", "contrainte_penale",
                      "peine_de_substitution", "mesure_et_sanction_educative",
                      "dispense_de_peine"]
GRAINE = "justi-scan-1"
PART, MINIMUM = 0.05, 30
CHAMPS_FEUILLE = ["extraction", "fichier", "source_ref", "annee", "libelle_source",
                  "colonne_source", "valeur_lue", "verifie_par", "remarque"]


@dataclass
class Controle:
    nom: str
    verifies: int = 0
    non_verifiables: int = 0
    ecarts: list[str] = field(default_factory=list)

    @property
    def inconnus(self) -> list[str]:
        return [e for e in self.ecarts if e not in ECARTS_CONNUS]


def controler_empreintes(raw: Path = RAW) -> Controle:
    c = Controle("Les fichiers de `data/raw/` ont leur empreinte d'origine")
    for nom, connue in lire_empreintes().items():
        c.verifies += 1
        if not (raw / nom).exists():
            c.ecarts.append(f"{nom} : absent")
        elif empreinte(raw / nom) != connue["sha256"]:
            c.ecarts.append(f"{nom} : modifié")
    return c


def controler_lignes(tables: dict[str, pl.DataFrame]) -> list[Controle]:
    """Contrôles qui se lisent ligne par ligne."""
    v = pl.col("valeur")
    vide = pl.col("source_ref").fill_null("") == ""
    regles = [
        ("Effectifs, durées et montants positifs ou nuls ; effectifs entiers",
         (v < 0) | ((pl.col("unite_mesure") == "nombre") & (v != v.round(0)))),
        ("Parts comprises entre 0 et 100",
         (pl.col("unite_mesure") == "pourcent") & ~v.is_between(0, 100)),
        ("Chaque ligne a une `source_ref` et une `unite_compte`",
         vide | pl.col("unite_compte").is_null()),
        ("Valeur nulle si et seulement si un motif d'absence est donné",
         v.is_null() != pl.col("motif_absence").is_not_null()),
        ("Vocabulaire du modèle respecté, aucun indicateur calculé",
         pl.any_horizontal(~pl.col(c).is_in(list(permis)).fill_null(False)
                           for c, permis in VOCABULAIRE.items())),
    ]
    resultats = []
    for nom, faute in regles:
        c = Controle(nom)
        for extraction, df in tables.items():
            portee = df.filter(pl.col("unite_mesure") == "pourcent") if "Parts" in nom else df
            c.verifies += portee.height
            c.ecarts += [f"{extraction} {ref}" for ref in portee.filter(faute)["source_ref"]]
        resultats.append(c)
    return resultats


def controler_doublons(tables) -> Controle:
    c = Controle("Aucun doublon sur la clé")
    for extraction, df in tables.items():
        c.verifies += df.height
        c.ecarts += [f"{extraction} {ref}"
                     for ref in df.filter(df.select(CLE).is_duplicated())["source_ref"]]
    return c


def controler_concordance(tables) -> Controle:
    """Une grandeur publiée dans plusieurs tableaux doit y avoir la même valeur."""
    c = Controle("Même grandeur, même valeur d'un tableau à l'autre")
    cle = [k for k in SCHEMA if k not in {
        "source_ref", "colonne_source", "valeur", "valeur_publiee", "motif_absence"}]
    for extraction, df in tables.items():
        groupes = (df.drop_nulls("valeur").group_by(cle)
                   .agg(pl.col("valeur").n_unique().alias("n"), pl.col("source_ref").sort())
                   .filter(pl.col("source_ref").list.len() > 1))
        c.verifies += groupes.height
        c.ecarts += sorted(f"{extraction} {' / '.join(refs)}"
                           for refs in groupes.filter(pl.col("n") > 1)["source_ref"])
    return c


def controler_annees(tables) -> Controle:
    c = Controle("Aucune année absente de la source n'est remplie, aucune ne manque")
    for extraction, df in tables.items():
        c.verifies += len(ANNEES[extraction])
        c.ecarts += [f"{extraction} {a}" for a in sorted(set(df["annee"]) ^ ANNEES[extraction], key=str)]
    return c


def comparer(c: Controle, repere: str, total, parts: list) -> None:
    """Un total ou une part masqués rendent la somme non vérifiable : rien n'est déduit."""
    if total is None or any(p is None for p in parts):
        c.non_verifiables += 1
        return
    c.verifies += 1
    if total != sum(parts):
        c.ecarts.append(f"{repere} : total {total:.0f}, somme {sum(parts):.0f}")


def sommer_annuel(c: Controle, nom: str, annuel: pl.DataFrame) -> None:
    cellules = dict(annuel.select("source_ref", "valeur").iter_rows())
    libelles = dict(annuel.select("source_ref", "libelle_source").iter_rows())
    for feuille, (total, parts) in COLONNES_SOMMEES.items():
        debut = f"{feuille}!{total}"
        for ref in [r for r in cellules if r.startswith(debut) and r[len(debut):].isdigit()]:
            rang = ref[len(debut):]
            comparer(c, f"{nom} {ref}", cellules[ref],
                     [cellules.get(f"{feuille}!{p}{rang}") for p in parts])
    for feuille in ("1", "6"):  # crimes + délits + contraventions = toutes infractions
        colonne_b = [r for r in cellules if r.startswith(f"{feuille}!B")]
        rangs = [r[len(feuille) + 2:] for r in colonne_b if condamnations.lire_nature(libelles[r])]
        if len(rangs) != 3:
            raise ValueError(f"{nom}, feuille {feuille} : intertitres de nature {rangs}")
        for ref in [r for r in cellules if r.startswith(f"{feuille}!") and r.endswith("4")]:
            colonne = ref.split("!")[1].rstrip("0123456789")
            if ref == f"{feuille}!{colonne}4":
                comparer(c, f"{nom} {ref}", cellules[ref],
                         [cellules.get(f"{feuille}!{colonne}{r}") for r in rangs])


def sommer_infostat(c: Controle, df: pl.DataFrame) -> None:
    """Totaux des effectifs non arrondis, et parts recalculées dans la même figure."""
    v = dict(df.select("source_ref", "valeur").iter_rows())
    sommes = [(f"F3!{x}4", [f"F3!{x}5", f"F3!{x}6"]) for x in "CDE"]
    sommes += [(f"F3!{x}6", [f"F3!{x}7", f"F3!{x}8"]) for x in "CDE"]
    sommes += [(f"F3!{x}8", [f"F3!{x}9", f"F3!{x}10"]) for x in "CDE"]
    sommes += [(f"F3!E{r}", [f"F3!C{r}", f"F3!D{r}"]) for r in range(4, 11)]
    sommes += [(f"F4!{x}7", [f"F4!{x}5", f"F4!{x}6"]) for x in "BCDEFGHI"]
    sommes += [(f"F6!D{r}", [f"F6!B{r}", f"F6!C{r}"]) for r in range(4, 12)]
    sommes += [(f"F6!{x}11", [f"F6!{x}{r}" for r in range(4, 11)]) for x in "BCD"]
    sommes += [(f"F7!D{r}", [f"F7!B{r}", f"F7!C{r}"]) for r in range(5, 12)]
    sommes += [(f"F7!{x}11", [f"F7!{x}{r}" for r in range(5, 11)]) for x in "BCD"]
    sommes += [(f"F9!B{r}", [f"F9!C{r}", f"F9!D{r}"]) for r in range(5, 9)]
    sommes += [(f"F9!{x}5", [f"F9!{x}{r}" for r in range(6, 9)]) for x in "BCD"]
    for total, parts in sommes:
        comparer(c, f"infostat_205 {total}", v[total], [v[p] for p in parts])
    parts = [(f"F7!{p}{r}", f"F7!{n}{r}", f"F7!{n}11") for p, n in zip("EFG", "BCD")
             for r in range(5, 11)]
    parts += [(f"F9!{p}{r}", f"F9!{n}{r}", f"F9!{n}5") for p, n in zip("EF", "CD")
              for r in range(6, 9)]
    parts += [(f"F3!{p}{r}", f"F3!{n}{r}", f"F3!{n}{base}") for p, n in zip("FG", "CD")
              for r, base in ((7, 6), (8, 6), (9, 8), (10, 8))]
    for part, numerateur, denominateur in parts:
        c.verifies += 1
        calcul = 100 * v[numerateur] / v[denominateur]
        if not math.isclose(v[part], calcul, abs_tol=1e-4):
            c.ecarts.append(f"infostat_205 {part} : part {v[part]:.4f}, recalculée {calcul:.4f}")


def controler_editions(tables) -> Controle:
    """2023 : séries longues et classeur annuel sont deux publications de la même édition."""
    c = Controle("Séries longues et classeur 2023 publient les mêmes nombres")
    annuel = tables["cond_annuel_2023"]
    peines = dict(annuel.filter(pl.col("source_ref").str.starts_with("2!B"))
                  .select("modalite", "valeur").iter_rows())
    serie = tables["cond_peines"].filter(pl.col("annee") == 2023)
    paires = [(m, v, peines.get(m)) for m, v in serie.select("modalite", "valeur").iter_rows()]
    infractions = dict(annuel.filter(pl.col("source_ref").str.starts_with("1!B"))
                       .select(pl.col("libelle_source").str.to_lowercase(), "valeur").iter_rows())
    serie = tables["cond_infractions"].filter(pl.col("annee") == 2023)
    for libelle, publie in (("Toutes infractions (1)", "total"),
                            ("viols", "viols et autres crimes de nature sexuelle")):
        paires.append((libelle, serie.filter(pl.col("libelle_source") == libelle)["valeur"].item(),
                       infractions[publie]))
    for nom, a, b in paires:
        if a is None or b is None:
            c.non_verifiables += 1
            continue
        c.verifies += 1
        if a != b:
            c.ecarts.append(f"2023 {nom} : série {a:.0f}, classeur {b:.0f}")
    return c


def controler_sous_totaux(tables) -> Controle:
    c = Controle("Les sous-totaux correspondent aux totaux publiés")

    for annee in condamnations.FICHIERS:
        sommer_annuel(c, f"cond_annuel_{annee}", tables[f"cond_annuel_{annee}"])

    peines = tables["cond_peines"]
    for annee in sorted(set(peines["annee"])):
        valeurs = dict(peines.filter(pl.col("annee") == annee)
                       .select("modalite", "valeur").iter_rows())
        # Une peine qui n'existe pas encore est vide dans la source, pas masquée.
        parts = [valeurs[p] for p in PEINES_PRINCIPALES if valeurs[p] is not None]
        comparer(c, f"cond_peines {annee}", valeurs["toutes"], parts)

    infractions = tables["cond_infractions"]
    racines = infractions.filter(pl.col("famille_source").is_null())
    for annee in sorted(set(racines["annee"])):
        lignes = racines.filter(pl.col("annee") == annee)
        est_total = lignes["libelle_source"].str.starts_with("Toutes infractions")
        comparer(c, f"cond_infractions {annee}", lignes.filter(est_total)["valeur"].item(),
                 lignes.filter(~est_total)["valeur"].to_list())

    sommer_infostat(c, tables["infostat_205"])

    for extraction, personne in (("ssmsi_victimes", "victime"), ("ssmsi_mis_en_cause", "auteur")):
        age, tranche = f"{personne}_age", f"{personne}_tranche_age"
        for (annee, libelle), df in sorted(
                tables[extraction].group_by("annee", "libelle_source")):
            ages = dict(df.filter(pl.col(tranche).is_null()).select(age, "valeur").iter_rows())
            repere = f"{extraction} {libelle} {annee}"
            comparer(c, repere, ages.get("ensemble"), [ages.get("majeur"), ages.get("mineur")])
            for groupe in ("majeur", "mineur"):
                detail = df.filter((pl.col(age) == groupe) & pl.col(tranche).is_not_null())
                if detail.height:
                    comparer(c, f"{repere} {groupe}", ages.get(groupe),
                             detail["valeur"].to_list())
    return c


@cache
def lire_cellules(extraction: str, raw: Path = RAW) -> dict[str, object]:
    """Toutes les cellules du fichier d'origine, adressées comme `source_ref`."""
    chemin = raw / FICHIERS[extraction]
    if extraction == "ssmsi_regions":
        with chemin.open(encoding="utf-8-sig", newline="") as f:
            return {f"REG!ligne {n}": int(l["nombre"]) if l["nombre"].isdigit() else l["nombre"]
                    for n, l in enumerate(csv.DictReader(f, delimiter=";"), start=2)}
    if chemin.suffix == ".ods":
        return {f"{feuille}!{ref}": v for feuille, cellules in lire_ods(chemin).items()
                for ref, v in cellules.items()}
    classeur = openpyxl.load_workbook(chemin, data_only=True)
    return {f"{ws.title}!{cellule.coordinate}": cellule.value
            for ws in classeur for rangee in ws.iter_rows() for cellule in rangee}


def controler_relecture(tables, raw: Path = RAW) -> Controle:
    c = Controle("Chaque valeur est retrouvée dans sa cellule d'origine")
    for extraction, df in tables.items():
        cellules = lire_cellules(extraction, raw)
        for ref, valeur, motif in df.select("source_ref", "valeur", "motif_absence").iter_rows():
            c.verifies += 1
            lu = lire_valeur(cellules[ref]) if ref in cellules else None
            if lu is None or (lu["valeur"], lu["motif_absence"]) != (valeur, motif):
                c.ecarts.append(f"{extraction} {ref}")
    return c


def tirer_echantillon(tables) -> list[dict]:
    """5 % de chaque extraction, 30 au minimum.

    Le tirage dépend seulement de la cellule : ajouter une source ne change pas les autres.
    """
    lignes = []
    for extraction, df in tables.items():
        rang = lambda l: hashlib.sha256(
            f"{GRAINE}|{extraction}|{l['source_ref']}".encode()).hexdigest()
        taille = min(df.height, max(MINIMUM, math.ceil(df.height * PART)))
        for l in sorted(df.iter_rows(named=True), key=rang)[:taille]:
            lignes.append({"extraction": extraction, "fichier": FICHIERS[extraction],
                           "source_ref": l["source_ref"], "annee": str(l["annee"]),
                           "libelle_source": l["libelle_source"],
                           "colonne_source": l["colonne_source"],
                           "valeur_lue": "", "verifie_par": "", "remarque": ""})
    return lignes


def lire_feuille(chemin: Path = FEUILLE) -> list[dict]:
    if not chemin.exists():
        return []
    with chemin.open(encoding="utf-8-sig", newline="") as f:
        separateur = ";" if ";" in f.readline() else ","  # Excel français enregistre avec « ; »
        f.seek(0)
        return list(csv.DictReader(f, delimiter=separateur))


def completer_feuille(tirage: list[dict], existante: list[dict]) -> list[dict]:
    """Garde toute ligne déjà remplie, même si elle ne fait plus partie du tirage."""
    cle = lambda l: (l["extraction"], l["source_ref"])
    remplies = {cle(l): l for l in existante
                if l["valeur_lue"] or l["verifie_par"] or l["remarque"]}
    return [remplies.pop(cle(l), l) for l in tirage] + list(remplies.values())


def controler_feuille(tables, feuille: list[dict]) -> Controle:
    """Compare ce que l'humain a lu au contenu brut extrait (nombre ou marqueur)."""
    c = Controle("Échantillon de 5 % vérifié à la main")
    publies = {(e, ref): (valeur, publie) for e, df in tables.items() for ref, valeur, publie in
               df.select("source_ref", "valeur", "valeur_publiee").iter_rows()}
    for l in feuille:
        lu = "".join(l["valeur_lue"].split()).replace(",", ".")
        if not lu:
            c.non_verifiables += 1
            continue
        c.verifies += 1
        valeur, publie = publies.get((l["extraction"], l["source_ref"]), (None, None))
        if valeur is None:
            conforme = lu == (publie or "vide")
        else:
            try:
                conforme = math.isclose(float(lu), valeur, abs_tol=1e-6)
            except ValueError:
                conforme = False
        if not conforme:
            c.ecarts.append(f"{l['extraction']} {l['source_ref']} : lu {l['valeur_lue']}")
    return c


def controler_faits(faits: pl.DataFrame, tables, categories: list[dict]) -> Controle:
    """Base harmonisée : mêmes nombres que les extractions, rattachements cohérents."""
    c = Controle("Base harmonisée : valeurs identiques aux extractions, catégories cohérentes")
    origine = {(FICHIERS[e], ref): (v, m) for e, df in tables.items() for ref, v, m in
               df.select("source_ref", "valeur", "motif_absence").iter_rows()}
    connues = {l["categorie_id"]: l["victime_mineure"] for l in categories}
    permis = {"oui": {"mineur"}, "non": {"majeur"}}
    vus = {}
    for l in faits.iter_rows(named=True):
        c.verifies += 1
        cle = (l["fichier"], l["source_ref"])
        repere = f"faits {l['fichier']} {l['source_ref']}"
        if origine.get(cle, "absente") != (l["valeur"], l["motif_absence"]):
            c.ecarts.append(f"{repere} : valeur différente de l'extraction")
        if cle in vus:
            c.ecarts.append(f"{repere} : en double")
        vus[cle] = l
        mineure = connues.get(l["categorie_id"])
        if mineure is None:
            c.ecarts.append(f"{repere} : catégorie inconnue")
        elif l["victime_age"] not in permis.get(mineure, {l["victime_age"]}):
            c.ecarts.append(f"{repere} : âge de la victime contraire à la catégorie")
    for (fichier, ref), l in vus.items():
        if l["repetition_de"] is None:
            continue
        premiere = vus.get((fichier, l["repetition_de"]))
        if premiere is None or premiere["repetition_de"] is not None or (
                l["valeur"] is not None and l["valeur"] != premiere["valeur"]):
            c.ecarts.append(f"faits {fichier} {ref} : répétition incohérente")
    return c


def rediger(controles: list[Controle]) -> str:
    nombre = lambda n: f"{n:,}".replace(",", " ")
    sortie = ["# Contrôles", "",
              "Fichier généré par `python -m src.validate`. Ne pas modifier à la main.", "",
              "| Contrôle | Vérifiés | Non vérifiables | Écarts connus | Écarts nouveaux |",
              "|---|---:|---:|---:|---:|"]
    for c in controles:
        sortie.append(f"| {c.nom} | {nombre(c.verifies)} | {nombre(c.non_verifiables)} "
                      f"| {len(c.ecarts) - len(c.inconnus)} | {len(c.inconnus)} |")
    sortie += ["", "« Non vérifiable » : le total ou une composante est masqué ou absent. "
               "Rien n'est déduit par différence.", "", "## Écarts", ""]
    for c in controles:
        sortie += [f"- {e} ({'connu' if e in ECARTS_CONNUS else '**nouveau**'})" for e in c.ecarts]
    if not any(c.ecarts for c in controles):
        sortie.append("Aucun.")
    sortie += ["", "Les écarts connus viennent des fichiers publiés : voir "
               "[anomalies_sources.md](anomalies_sources.md).", "",
               "## Vérification manuelle", "",
               "**Pas encore faite.** L'échantillon de 5 % sera tiré sur la base harmonisée, "
               "une fois les rattachements validés.", ""]
    return "\n".join(sortie)


def controler(tables) -> list[Controle]:
    return [controler_empreintes(), controler_relecture(tables), controler_sous_totaux(tables),
            controler_concordance(tables), controler_editions(tables),
            *controler_lignes(tables), controler_doublons(tables), controler_annees(tables)]


def main() -> int:
    tables = charger()
    controles = controler(tables)
    with (RACINE / "config" / "categories.csv").open(encoding="utf-8", newline="") as f:
        categories = list(csv.DictReader(f))
    controles.append(controler_faits(pl.read_parquet(FAITS), tables, categories))
    RAPPORT.write_text(rediger(controles), encoding="utf-8")

    for c in controles:
        etat = "ÉCART" if c.inconnus else "ok"
        print(f"{etat:6} {c.nom} : {c.verifies} vérifiés, {c.non_verifiables} non vérifiables, "
              f"{len(c.ecarts)} écart(s)")
        for e in c.inconnus[:20]:
            print(f"         {e}")
    return int(any(c.inconnus for c in controles))


if __name__ == "__main__":
    sys.exit(main())
