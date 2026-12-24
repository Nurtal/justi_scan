"""Base harmonisée : rattache les valeurs extraites aux catégories du projet.

Usage : python -m src.harmonize
Lit data/interim/extractions/ et config/ ; écrit data/final/ (Parquet et CSV) et
docs/harmonisation.md. Aucune valeur n'est calculée, additionnée ou convertie.

PROVISOIRE : tous les rattachements sont `a_valider` jusqu'à la relecture d'un pénaliste.
"""

import csv
import re
import sys

import polars as pl

from src.collect import RACINE, charger_sources, lire_empreintes
from src.extract.commun import SCHEMA, identifiant
from src.extract.fichiers import FICHIERS, charger

CONFIG = RACINE / "config"
FINAL = RACINE / "data" / "final"
RAPPORT = RACINE / "docs" / "harmonisation.md"
# Tout libellé qui évoque le sujet doit figurer dans correspondances.csv, même sans catégorie.
SUJET = re.compile(r"viols?\b|mineur|sexuel|m(oe|œ)urs|prox[ée]n|prostitu|porno", re.IGNORECASE)
CHAMPS = ["source_id", "fichier", "source_ref", "annee", "periode", "etape", "unite_compte",
          "nature_infraction", "famille_source", "libelle_source", "colonne_source",
          "categorie_id", "qualite_correspondance", "statut_validation", "juridiction",
          "type_condamnation", "modalite", "auteur_age", "auteur_tranche_age", "victime_age",
          "victime_tranche_age", "indicateur", "valeur", "unite_mesure", "valeur_publiee",
          "motif_absence", "champ_geo", "statut", "repetition_de"]
# Ce qui définit une grandeur, quel que soit le tableau où elle est publiée.
GRANDEUR = [c for c in CHAMPS if c in SCHEMA and c not in {
    "source_ref", "famille_source", "libelle_source", "colonne_source", "valeur",
    "valeur_publiee", "motif_absence"}] + ["categorie_id", "libelle_norme"]


class RattachementInvalide(Exception):
    """Un libellé n'a pas de rattachement, ou en a plusieurs."""


def norme(libelle: str) -> str:
    """Efface accents, casse, ligatures et ponctuation, mais garde <= et > (seuils d'ITT)."""
    libelle = libelle.replace("œ", "oe").replace("<=", " inf ").replace(">", " sup ")
    return identifiant(libelle)


def lire_config(nom: str) -> list[dict]:
    with (CONFIG / nom).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def trouver(regles: list[dict], libelle: str, nature: str | None, victime_age: str) -> dict | None:
    retenues = []
    for r in regles:
        if r["libelle_source"] != "*" and norme(r["libelle_source"]) != norme(libelle):
            continue
        if r["nature_source"] and r["nature_source"] != (nature or "aucune"):
            continue
        if r["majorite_source"] not in ("", "*") and r["majorite_source"].lower() != victime_age:
            continue
        retenues.append(r)
    if len(retenues) > 1:
        raise RattachementInvalide(f"plusieurs rattachements : {libelle!r} ({nature})")
    return retenues[0] if retenues else None


def rattacher(df: pl.DataFrame, regles: list[dict]) -> pl.DataFrame:
    """Ajoute catégorie et qualité ; lève si un libellé du sujet est oublié."""
    source = df["source_id"][0]
    regles = [r for r in regles if r["source_id"] == source]
    # Pour un mis en cause, `majorite_source` = « * » : l'âge publié n'est pas celui de la victime.
    if set(df["unite_compte"]) == {"mis_en_cause"} and source == "ssmsi_caract":
        regles = [r for r in regles if r["source_ref"].startswith("MEC")]
    elif source == "ssmsi_caract":
        regles = [r for r in regles if r["source_ref"].startswith("VICT")]
    cles = df.select("libelle_source", "nature_infraction", "victime_age").unique()
    lignes = []
    for libelle, nature, victime in cles.iter_rows():
        r = trouver(regles, libelle, nature, victime)
        if r is None and SUJET.search(libelle):
            raise RattachementInvalide(f"{source} : {libelle!r} absent de correspondances.csv")
        lignes.append((libelle, nature, victime, norme(libelle),
                       (r["categorie_id"] or None) if r else None,
                       r["qualite_correspondance"] if r else "aucune",
                       r["statut_validation"] if r else None))
    table = pl.DataFrame(lignes, orient="row", schema={
        "libelle_source": pl.String, "nature_infraction": pl.String, "victime_age": pl.String,
        "libelle_norme": pl.String, "categorie_id": pl.String,
        "qualite_correspondance": pl.String, "statut_validation": pl.String})
    return df.join(table, on=["libelle_source", "nature_infraction", "victime_age"],
                   how="left", nulls_equal=True, maintain_order="left")


def reperer_repetitions(df: pl.DataFrame) -> pl.DataFrame:
    """`repetition_de` = première cellule publiant la même grandeur, une valeur lisible d'abord.

    Garder les lignes où il est nul évite de compter deux fois un nombre publié dans plusieurs
    tableaux. Une valeur masquée ici et publiée là renvoie à la cellule publiée.
    """
    df = df.with_row_index("rang")
    premiers = (df.sort(pl.col("valeur").is_null(), "rang")
                .group_by(GRANDEUR, maintain_order=True)
                .agg(pl.col("source_ref").first().alias("premiere"),
                     pl.col("valeur").drop_nulls().n_unique().alias("n")))
    if (premiers["n"] > 1).any():
        raise RattachementInvalide(
            f"valeurs discordantes : {premiers.filter(pl.col('n') > 1)['premiere'].to_list()}")
    return (df.join(premiers, on=GRANDEUR, how="left", nulls_equal=True).sort("rang")
            .with_columns(pl.when(pl.col("premiere") != pl.col("source_ref"))
                          .then("premiere").alias("repetition_de")))


def harmoniser(tables: dict[str, pl.DataFrame]) -> tuple[pl.DataFrame, pl.DataFrame]:
    """Renvoie (faits rattachés, libellés laissés de côté)."""
    regles = lire_config("correspondances.csv")
    mineures = [c["categorie_id"] for c in lire_config("categories.csv")
                if c["victime_mineure"] == "oui"]
    faits, ecartes = [], []
    for extraction, df in tables.items():
        df = rattacher(df, regles).with_columns(pl.lit(FICHIERS[extraction]).alias("fichier"))
        ecartes.append(df.filter(pl.col("categorie_id").is_null())
                       .group_by("source_id", "libelle_norme")
                       .agg(pl.col("libelle_source").first(), pl.len().alias("lignes")))
        df = df.filter(pl.col("categorie_id").is_not_null())
        if df.is_empty():
            continue
        # Le libellé dit que la victime est mineure ; l'extraction, elle, ne l'interprète pas.
        df = df.with_columns(
            pl.when((pl.col("victime_age") == "inconnu") & pl.col("categorie_id").is_in(mineures))
            .then(pl.lit("mineur")).otherwise("victime_age").alias("victime_age"))
        faits.append(reperer_repetitions(df).select(CHAMPS))
    ecartes = (pl.concat(ecartes).group_by("source_id", "libelle_norme")
               .agg(pl.col("libelle_source").first(), pl.col("lignes").sum())
               .sort("source_id", "libelle_norme"))
    return pl.concat(faits), ecartes


def table_sources() -> pl.DataFrame:
    empreintes = lire_empreintes()
    lignes = []
    for s in charger_sources():
        for f in s["fichiers"]:
            e = empreintes.get(f["nom"], {})
            lignes.append({"source_id": s["id"], "titre": s["titre"], "fichier": f["nom"],
                           "url": f["url"], "page": s["page"], "licence": s["licence"],
                           "date_recuperation": e.get("date_recuperation"),
                           "sha256": e.get("sha256")})
    return pl.DataFrame(lignes)


def rediger(faits: pl.DataFrame, ecartes: pl.DataFrame) -> str:
    categories = {c["categorie_id"]: c for c in lire_config("categories.csv")}
    resume = (faits.group_by("categorie_id", "source_id")
              .agg(pl.len().alias("lignes"), pl.col("repetition_de").is_null().sum().alias("uniques"),
                   (pl.col("valeur").is_null() & pl.col("repetition_de").is_null()).sum().alias("nulles"),
                   pl.col("libelle_source").n_unique().alias("libelles"),
                   pl.col("annee").min().alias("debut"), pl.col("annee").max().alias("fin")))
    ordre = {g: i for i, g in enumerate(("etude", "reference_sexuelle", "reference_violences",
                                         "contexte"))}
    lignes = sorted(resume.iter_rows(named=True), key=lambda l: (
        ordre[categories[l["categorie_id"]]["groupe"]], l["categorie_id"], l["source_id"]))
    sortie = ["# Harmonisation", "",
              "Fichier généré par `python -m src.harmonize`. Ne pas modifier à la main.", "",
              "**Provisoire** : tous les rattachements attendent la relecture d'un pénaliste. "
              "Aucune conclusion ne doit en être tirée.", "",
              f"{faits.height} valeurs rattachées, dont "
              f"{faits['repetition_de'].null_count()} grandeurs distinctes. Les autres répètent "
              "un nombre déjà publié dans un autre tableau (`repetition_de`).", "",
              "| Groupe | Catégorie | Source | Valeurs | Grandeurs distinctes | dont masquées "
              "ou absentes | Libellés | Années |", "|---|---|---|---:|---:|---:|---:|---|"]
    for l in lignes:
        sortie.append(f"| {categories[l['categorie_id']]['groupe']} | `{l['categorie_id']}` "
                      f"| `{l['source_id']}` | {l['lignes']} | {l['uniques']} | {l['nulles']} "
                      f"| {l['libelles']} | {l['debut']}-{l['fin']} |")
    vides = [c for c in categories if c not in set(faits["categorie_id"])]
    sortie += ["", "## Catégories sans aucune donnée publiée", "",
               ", ".join(f"`{c}`" for c in vides) + ".", "",
               "## Pièges de lecture", "",
               "- Les catégories **se recoupent** : `viol_toutes_victimes` contient `viol_mineur` "
               "et `viol`. Ne jamais les additionner.",
               "- Une catégorie peut réunir **plusieurs libellés** (quatre lignes pour `viol` dans "
               "les classeurs annuels). La base garde chaque ligne et n'en fait pas la somme.",
               "- `viol_mineur` n'a pas le même contenu selon la source : moins de 15 ans dans les "
               "classeurs annuels, tous les mineurs dans Infostat 205 et au SSMSI.",
               "- `viol` et `agression_sexuelle` (référence) peuvent contenir des victimes "
               "mineures.", "", "## Libellés du sujet laissés sans catégorie", ""]
    for r in lire_config("correspondances.csv"):
        if not r["categorie_id"]:
            sortie.append(f"- `{r['source_id']}`, « {r['libelle_source']} » : {r['justification']}")
    sortie += ["", f"Les {ecartes.height} libellés sans catégorie, presque tous étrangers au sujet "
               "(vols, circulation, etc.), restent dans `data/interim/extractions/`.", ""]
    return "\n".join(sortie)


def main() -> int:
    faits, ecartes = harmoniser(charger())
    FINAL.mkdir(parents=True, exist_ok=True)
    tables = {"faits": faits, "sources": table_sources()}
    for nom in ("categories", "correspondances", "ruptures_series"):
        tables[nom] = pl.read_csv(CONFIG / f"{nom}.csv", infer_schema=False)
    for nom, df in tables.items():
        df.write_parquet(FINAL / f"{nom}.parquet")
        df.write_csv(FINAL / f"{nom}.csv")
        print(f"{nom:16} {df.height:6} lignes")
    RAPPORT.write_text(rediger(faits, ecartes), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
