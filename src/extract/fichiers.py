"""Fichier d'origine et table extraite de chaque extraction."""

import polars as pl

from src.collect import RACINE
from src.extract import condamnations, infostat, series, ssmsi

SORTIE = RACINE / "data" / "interim" / "extractions"
FICHIERS = {
    **{f"cond_annuel_{a}": nom for a, nom in condamnations.FICHIERS.items()},
    "cond_infractions": series.INFRACTIONS,
    "cond_peines": series.PEINES,
    "infostat_205": infostat.FICHIER,
    "ssmsi_victimes": ssmsi.VICTIMES,
    "ssmsi_mis_en_cause": ssmsi.MIS_EN_CAUSE,
    "ssmsi_regions": ssmsi.REGIONS,
}


def charger() -> dict[str, pl.DataFrame]:
    return {nom: pl.read_parquet(SORTIE / f"{nom}.parquet") for nom in FICHIERS}
