"""Schéma des extractions et lecture des valeurs publiées."""

import re
import unicodedata

import polars as pl

SCHEMA = {
    "source_id": pl.String,
    "source_ref": pl.String,          # feuille!cellule, ou fichier!ligne pour un CSV
    "annee": pl.Int32,
    "periode": pl.String,             # « 2017-2024 » si la valeur cumule des années ; annee est nulle
    "etape": pl.String,
    "unite_compte": pl.String,
    "nature_infraction": pl.String,   # crime, delit, contravention_5e ; nul si non précisé
    "famille_source": pl.String,      # ligne parente publiée : lève l'ambiguïté des libellés répétés
    "libelle_source": pl.String,
    "colonne_source": pl.String,      # en-tête exact publié
    "juridiction": pl.String,
    "type_condamnation": pl.String,
    "modalite": pl.String,            # peine, quantum ou mesure ; « toutes » par défaut
    "auteur_age": pl.String,
    "auteur_tranche_age": pl.String,
    "victime_age": pl.String,         # majeur, mineur, ensemble, inconnu
    "victime_tranche_age": pl.String,
    "indicateur": pl.String,
    "valeur": pl.Float64,
    "unite_mesure": pl.String,
    "valeur_publiee": pl.String,      # contenu brut de la cellule
    "motif_absence": pl.String,
    "champ_geo": pl.String,
    "statut": pl.String,
}

DEFAUTS = {
    "annee": None,
    "periode": None,
    "nature_infraction": None,
    "famille_source": None,
    "colonne_source": None,
    "juridiction": "toutes",
    "type_condamnation": "toutes",
    "modalite": "toutes",
    "auteur_age": "ensemble",
    "auteur_tranche_age": None,
    "victime_age": "inconnu",
    "victime_tranche_age": None,
    "indicateur": "effectif",
    "unite_mesure": "nombre",
}

MOTIFS = {
    "nc": "secret_statistique_5_ou_plus",
    "<5": "secret_statistique_moins_de_5",
    "secr.": "secret_statistique",
    "so": "sans_objet",
    "-": "sans_objet",
    "nd": "non_disponible",
}


def texte(valeur) -> str:
    return " ".join(str(valeur).split()) if valeur is not None else ""


def lire_valeur(brut) -> dict:
    """Une valeur non numérique donne `valeur` nulle et un motif, jamais un zéro."""
    publie = texte(brut)
    if isinstance(brut, (int, float)) and not isinstance(brut, bool):
        # 74.60000000000001 : artefact binaire du classeur, pas une précision publiée.
        return {"valeur": round(float(brut), 6), "valeur_publiee": publie, "motif_absence": None}
    motif = MOTIFS.get(publie, "anomalie_source") if publie else "cellule_vide"
    return {"valeur": None, "valeur_publiee": publie or None, "motif_absence": motif}


def identifiant(libelle: str) -> str:
    """« dont avec sursis total » -> `avec_sursis_total` ; appels de note retirés."""
    sans_accent = unicodedata.normalize("NFKD", libelle).encode("ascii", "ignore").decode()
    sans_note = re.sub(r"(?<=[A-Z])\d\b|\(\d\)|\*", "", sans_accent)
    mots = re.sub(r"[^a-z0-9]+", "_", sans_note.lower()).strip("_")
    return mots.removeprefix("dont_")


def ligne(**champs) -> dict:
    return DEFAUTS | champs


def tableau(lignes: list[dict]) -> pl.DataFrame:
    inconnus = {c for l in lignes for c in l} - SCHEMA.keys()
    if inconnus:
        raise ValueError(f"champs hors schéma : {inconnus}")
    df = pl.DataFrame(lignes, schema=SCHEMA, strict=True)
    if df["source_ref"].is_duplicated().any():
        raise ValueError("une cellule a été extraite deux fois")
    return df
