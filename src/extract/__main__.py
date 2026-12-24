"""Usage : python -m src.extract. Écrit data/interim/extractions/<nom>.parquet."""

import sys

from src.collect import RACINE
from src.extract import condamnations, series, ssmsi

SORTIE = RACINE / "data" / "interim" / "extractions"
EXTRACTEURS = {
    "cond_annuel": condamnations.extraire,
    "cond_infractions": series.extraire_infractions,
    "cond_peines": series.extraire_peines,
    "ssmsi_victimes": ssmsi.extraire_victimes,
    "ssmsi_mis_en_cause": ssmsi.extraire_mis_en_cause,
    "ssmsi_regions": ssmsi.extraire_regions,
}


def main() -> int:
    SORTIE.mkdir(parents=True, exist_ok=True)
    for nom, extraire in EXTRACTEURS.items():
        df = extraire()
        df.write_parquet(SORTIE / f"{nom}.parquet")
        print(f"{nom:20} {df.height:6} valeurs, dont {df['valeur'].null_count()} nulles motivées")
    print("infostat_205 : en attente du PDF dans data/raw/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
