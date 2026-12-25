"""Ce qu'on peut déduire de la nomenclature et des données, sans rien estimer.

Usage : python -m src.inferer
Écrit reports/deductions.md et reports/deductions_chiffres.csv.

Trois niveaux : « établi » (lu ou calculé dans une source), « probable » (indices concordants,
autres explications possibles) et « impossible ». Aucune valeur masquée n'est recalculée.
"""

import csv
import re
import sys

import polars as pl

from src.analyze import ANNEES, FINAL, REPORTS, Base, etendue, n, tableau, verifier
from src.collect import RACINE
from src.extract.fichiers import FICHIERS
from src.harmonize import norme

VIOL = "Viol sur mineurs de moins de 15 ans"
AGGRAVEE = "Atteinte ou agression sexuelle sur mineur avec circonstances aggravantes"
SIMPLE = "Atteinte sexuelle sur mineur sans circonstance aggravante"
AUTRES = "Autres atteintes aux moeurs sur mineurs"
AGRESSION = "Agression sexuelle"
AGRESSION_ASC = "Agression sexuelle par ascendant ou personne ayant autorité"
VIOL_ASC = "Viol par ascendant ou personne ayant autorité"
VIOL_SIMPLE = "Viol simple et autres"
NOMS = {VIOL: "Viol, moins de 15 ans", AGGRAVEE: "Atteinte ou agression, aggravée",
        SIMPLE: "Atteinte sans circ. aggravante", AUTRES: "Autres atteintes aux mœurs",
        "Total": "Toutes infractions, tous contentieux"}
SANS_DONNEES = ("pedopornographie", "sollicitation_mineur", "recours_prostitution_mineur",
                "corruption_mineur", "proxenetisme_mineur")
MINEURS = ("moins de 13 ans", "de 13 ans à moins de 16 ans", "de 16 ans à moins de 18 ans")
PLUS_DE_40 = ("de 40 ans à moins de 60 ans", "60 ans et plus")


class Tables:
    def __init__(self, faits: pl.DataFrame):
        self.base, self.faits = Base(faits), faits

    def t17(self, annee, libelle, modalite, type_condamnation="toutes"):
        return self.une(annee, "17", libelle, modalite=modalite,
                        type_condamnation=type_condamnation)

    def une(self, annee, feuille, libelle, **filtres):
        trouvees = [l for l in self.base.lignes.values()
                    if l["fichier"] == FICHIERS[f"cond_annuel_{annee}"]
                    and l["source_ref"].startswith(feuille + "!")
                    and norme(l["libelle_source"]) == norme(libelle)
                    and all(l[c] == v for c, v in filtres.items())]
        if len(trouvees) != 1:
            raise ValueError(f"{annee}, tableau {feuille}, {libelle}, {filtres} : "
                             f"{len(trouvees)} lignes")
        return trouvees[0]

    def part_somme(self, usage, parties, tout) -> float | None:
        """Part d'une somme. Une seule partie masquée suffit à ne rien calculer."""
        if tout["valeur"] is None or any(p["valeur"] is None for p in parties):
            return None
        return self.base.note(usage, 100 * sum(p["valeur"] for p in parties) / tout["valeur"],
                              "part : 100 × somme des premiers / dernier", *parties, tout)

    def part_multiples(self, libelle, annee):
        unique = self.t17(annee, libelle, "infraction_principale", "infraction_unique")
        multiple = self.t17(annee, libelle, "infraction_principale", "infractions_multiples")
        if unique["valeur"] is None or multiple["valeur"] is None:
            return None
        return self.base.note(f"part des condamnations à infractions multiples, {libelle}, {annee}",
                              100 * multiple["valeur"] / (unique["valeur"] + multiple["valeur"]),
                              "part : 100 × premier / (premier + second)", multiple, unique)

    def confiscations(self, libelle, annee):
        mesure = self.une(annee, "20", libelle, modalite="complementaire_confiscation")
        tout = self.une(annee, "1", libelle, modalite="toutes", juridiction="toutes",
                        indicateur="effectif")
        return self.base.part(f"confiscations pour 100 condamnations, {libelle}, {annee}", mesure, tout)


def nomenclature() -> tuple[str, dict]:
    with (RACINE / "config" / "perimetre.csv").open(encoding="utf-8") as f:
        tous = list(csv.DictReader(f))
    etude = [l for l in tous if l["groupe"] == "etude"]
    par = {g: sum(l["sous_groupe"] == g for l in etude) for g in {l["sous_groupe"] for l in etude}}
    c = {"etude": len(etude), "sans_donnees": sum(par[g] for g in SANS_DONNEES),
         "images": par["pedopornographie"],
         "inceste": sum("INCEST" in l["libelle"] for l in etude),
         "numerique": sum(bool(re.search("ELECTRONIQUE|EN LIGNE|RESEAU DE COMM", l["libelle"]))
                          for l in etude),
         "reference": sum(l["groupe"] == "reference_sexuelle" for l in tous)}
    verifier(c["images"] == max(par.values()), "les images sont le groupe qui compte le plus de codes")
    verifier(2 * c["sans_donnees"] > c["etude"], "plus de la moitié des codes sans donnée")
    return f"""### 1. La loi distingue finement, la publication efface

Notre périmètre compte **{c["etude"]} codes NATINF** visant expressément une victime mineure. Dans les condamnations annuelles, ils se retrouvent dans **quatre lignes explicites** seulement, ou se perdent dans des lignes sans âge.

- **{c["sans_donnees"]} codes sur {c["etude"]}** concernent des infractions sans aucun chiffre isolé : images, corruption, sollicitation, prostitution et proxénétisme de mineurs.
- Les images à caractère pornographique de mineurs forment le groupe qui a **le plus de codes ({c["images"]})**, et aucun chiffre.
- **{c["inceste"]} codes** nomment l'inceste sur mineur, et {c["numerique"]} un moyen de communication en ligne. Aucune ligne publiée ne les isole.

**Déduction** : cette part du manque ne vient pas de la nomenclature. L'administration enregistre des codes assez précis : publier les condamnations par code, ou par groupe de codes, suffirait. Un nombre de codes ne dit rien du nombre de faits.
""", c


def victimes(t: Tables) -> str:
    lignes = {l["victime_tranche_age"]: l for l in t.faits.filter(
        (pl.col("source_id") == "ssmsi_caract") & (pl.col("unite_compte") == "victime")
        & (pl.col("libelle_source") == "Violences sexuelles") & (pl.col("annee") == 2025)
        & (pl.col("victime_age") != "ensemble")
        & (pl.col("victime_tranche_age").is_not_null() | (pl.col("victime_age") == "mineur"))
    ).iter_rows(named=True)}
    tout = lignes[None]
    moins_10 = t.part_somme("part des moins de 10 ans parmi les victimes mineures, 2025",
                            [lignes["0 à 4 ans"], lignes["5 à 9 ans"]], tout)
    moins_15 = t.part_somme("part des moins de 15 ans parmi les victimes mineures, 2025",
                            [lignes[a] for a in ("0 à 4 ans", "5 à 9 ans", "10 à 14 ans")], tout)
    par_age, sortie = {}, []
    for tranche, duree in (("0 à 4 ans", 5), ("5 à 9 ans", 5), ("10 à 14 ans", 5),
                           ("15 à 17 ans", 3), ("18 à 19 ans", 2), ("20 à 24 ans", 5),
                           ("25 à 29 ans", 5)):
        l = lignes[tranche]
        par_age[tranche] = t.base.note(f"victimes par année d'âge, {tranche}, 2025",
                                       l["valeur"] / duree, f"publié / {duree}", l)
        sortie.append([tranche, n(l["valeur"]), n(par_age[tranche])])
    verifier(max(par_age, key=par_age.get) == "15 à 17 ans", "maximum à 15-17 ans")
    verifier(sorted(par_age, key=par_age.get)[-2] == "10 à 14 ans", "puis 10-14 ans")
    verifier(30 < moins_10 < 36, "un tiers de moins de 10 ans")
    return f"""### 2. Les victimes enregistrées sont souvent très jeunes

Parmi les mineurs enregistrés comme victimes de violences sexuelles en 2025, **{n(moins_15, 1)} % ont moins de 15 ans** et **{n(moins_10, 1)} %, environ un sur trois, moins de 10 ans**.

{tableau(["Âge de la victime, 2025", "Victimes enregistrées", "Par année d'âge"], sortie)}

Les tranches n'ont pas la même largeur : la dernière colonne les rend comparables. Le maximum est à **15-17 ans**, puis 10-14 ans. Les plus petits peuvent être sous-représentés, car ils signalent moins facilement les faits eux-mêmes.
"""


def auteurs(t: Tables) -> str:
    def parts(libelle, tranches, nom):
        return [t.part_somme(f"condamnés {nom}, {libelle}, {a}",
                             [t.une(a, "22", libelle, auteur_tranche_age=x) for x in tranches],
                             t.une(a, "22", libelle, auteur_age="ensemble"))
                for a in (2023, 2024)]
    libelles = (VIOL, AGGRAVEE, SIMPLE, AUTRES, "Total")
    jeunes = {l: parts(l, MINEURS, "de moins de 18 ans") for l in libelles}
    ages = {l: parts(l, PLUS_DE_40, "de 40 ans et plus") for l in libelles}
    infostat = t.base.valeur("mis en cause mineurs, viol ou agression sexuelle sur mineur, %",
                             t.base.ligne("infostat_205", "F2!B6"))
    verifier(all(28 < x < 36 for l in (VIOL, AGGRAVEE) for x in jeunes[l] if x is not None),
             "environ un tiers de condamnés mineurs")
    verifier(max(jeunes["Total"]) < 7, "bien moins tous contentieux confondus")
    verifier(35 < infostat < 45, "environ quatre mis en cause sur dix sont mineurs")
    lignes = [[NOMS[l], *(n(x, 1) for x in jeunes[l]), *(n(x, 1) for x in ages[l])]
              for l in libelles]
    return f"""### 3. Les auteurs ne forment pas un profil unique

{tableau(["Âge des condamnés au moment des faits, en %", "Moins de 18 ans, 2023", "2024",
          "40 ans et plus, 2023", "2024"], lignes)}

- Environ **un tiers** des condamnations pour viol sur mineur de moins de 15 ans, ou pour atteinte ou agression aggravée, vise une personne mineure au moment des faits. Tous contentieux confondus, c'est {etendue(jeunes["Total"])}.
- Plus tôt dans la procédure, **{n(infostat, 1)} %** des mis en cause pour viol ou agression sexuelle sur mineur sont eux-mêmes mineurs (2017-2024).

**Déduction** : réduire le sujet à des adultes attirés par les enfants serait faux. Une part importante des faits condamnés se passe entre mineurs. Ces données n'observent aucun diagnostic : elles ne disent rien de la pédophilie, qui est une notion médicale. « Pédocriminalité » n'est pas non plus une catégorie juridique.
"""


def cumul(t: Tables) -> str:
    libelles = (VIOL, AGGRAVEE, SIMPLE, AUTRES, "Total")
    associees, multiples = {}, {}
    for l in libelles:
        associees[l] = [t.base.part(f"part des infractions associées, {l}, {a}",
                                    t.t17(a, l, "infraction_associee"), t.t17(a, l, "toutes"))
                        for a in ANNEES]
        multiples[l] = [t.part_multiples(l, a) for a in ANNEES]
    verifier(all(x > 55 for x in associees[AUTRES]), "plus de la moitié d'associées")
    verifier(all(x > max(associees[l][i] for l in libelles if l != AUTRES)
                 for i, x in enumerate(associees[AUTRES])), "part la plus élevée chaque année")
    verifier(all(x > 1.9 * y for x, y in zip(multiples[VIOL], multiples["Total"])),
             "environ deux fois plus que tous contentieux")
    lignes = [[NOMS[l], " / ".join(n(x, 1) for x in multiples[l]),
               " / ".join(n(x, 1) for x in associees[l])] for l in libelles]
    principal = t.base.valeur("condamnations, autres atteintes aux mœurs, 2024",
                              t.une(2024, "1", AUTRES, modalite="toutes", juridiction="toutes",
                                    indicateur="effectif"))
    total = t.base.valeur("infractions sanctionnées, autres atteintes aux mœurs, 2024",
                          t.t17(2024, AUTRES, "toutes"))
    return f"""### 4. Les condamnations comptées sous-estiment les infractions sanctionnées

Une condamnation est classée selon sa seule infraction **principale**. Les autres infractions jugées en même temps sont dites « associées ».

{tableau(["En %, 2022 / 2023 / 2024", "Condamnations visant plusieurs infractions",
          "Infractions qui sont seulement associées"], lignes)}

- Pour le viol sur mineur de moins de 15 ans, {etendue(multiples[VIOL])} des condamnations sanctionnent **plusieurs infractions**, contre {etendue(multiples["Total"])} tous contentieux confondus. Cela ne veut pas dire plusieurs victimes : la source ne le précise pas.
- Pour les « autres atteintes aux mœurs sur mineurs », la majorité des infractions sanctionnées est **invisible** dans le nombre de condamnations : {n(principal)} condamnations en 2024, mais {n(total)} infractions.

**Déduction** : les infractions de cette ligne sont souvent jugées avec une autre, qui peut être du même type. La source ne dit pas laquelle.
"""


def indices(t: Tables) -> str:
    def delai(libelle):
        return [t.base.valeur(f"délai faits-condamnation, {libelle}, {a}",
                              t.base.cherche(a, "4", libelle, "toutes", "duree_moyenne_procedure"))
                for a in ANNEES]
    d = {l: delai(l) for l in (VIOL, VIOL_ASC, VIOL_SIMPLE, AGGRAVEE, AGRESSION_ASC, AGRESSION)}
    verifier(all(a > 1.5 * b for a, b in zip(d[VIOL_ASC], d[VIOL_SIMPLE])), "délai long, viol")
    verifier(all(a > 2 * b for a, b in zip(d[AGRESSION_ASC], d[AGRESSION])), "délai long, délit")

    libelles = (AUTRES, SIMPLE, AGGRAVEE, AGRESSION, "Proxénétisme aggravé")
    conf = {l: [t.confiscations(l, a) for a in ANNEES] for l in libelles}
    verifier(all(1.8 < a / x < 4.8 for l in (SIMPLE, AGGRAVEE, AGRESSION)
                 for a, x in zip(conf[AUTRES], conf[l]) if x is not None),
             "confiscations environ deux à cinq fois plus fréquentes")
    noms = {**NOMS, VIOL_ASC: "Viol par ascendant ou autorité *", VIOL_SIMPLE: "Viol simple et autres *",
            AGRESSION_ASC: "Agression par ascendant ou autorité *", AGRESSION: "Agression sexuelle *",
            "Proxénétisme aggravé": "Proxénétisme aggravé *"}
    return f"""### 5. Des mineurs se cachent sans doute dans les lignes « par ascendant ou autorité »

{tableau(["Délai moyen entre faits et condamnation, en mois", "2022", "2023", "2024"],
         [[noms[l], *(n(x, 1) for x in v)] for l, v in d.items()])}

\\* Âge de la victime non précisé par le libellé.

Les lignes « par ascendant ou personne ayant autorité » ont un délai long, proche de celui des victimes mineures et très supérieur à celui des lignes simples.

**Déduction probable** : ces lignes contiennent beaucoup de victimes mineures au moment des faits. Une partie relève sans doute de l'inceste, mais pas toute : une « personne ayant autorité » peut aussi être un enseignant ou un entraîneur. Autre explication possible du délai : l'emprise retarde aussi la parole de victimes majeures. Aucune part ne peut être chiffrée.

### 6. « Autres atteintes aux mœurs » contient sans doute beaucoup d'exploitation

{tableau(["Confiscations pour 100 condamnations", "2022", "2023", "2024"],
         [[noms[l], *(n(x, 1) for x in v)] for l, v in conf.items()])}

Les confiscations y sont, selon l'année et la ligne comparée, environ deux à cinq fois plus fréquentes que dans les lignes d'atteinte ou d'agression sexuelle. Une condamnation peut comporter plusieurs mesures : ce n'est pas un pourcentage de condamnés.

**Déduction probable** : cette ligne comprend beaucoup d'infractions commises avec du matériel ou rapportant de l'argent, comme les images ou le proxénétisme. C'est un indice, pas une preuve : l'annexe 3 du rapport 2024 y range bien le proxénétisme de mineurs et l'« excitation de mineurs à la débauche », mais **ne cite pas les images**. Elle y place aussi des infractions sans caractère sexuel, comme la provocation à la mendicité ou le travail illégal d'enfants. Le total de la ligne n'est donc **ni une estimation, ni un plafond** pour l'exploitation sexuelle.
"""


def deduire(faits: pl.DataFrame) -> tuple[str, list[dict]]:
    t = Tables(faits)
    texte_nomenclature, _ = nomenclature()
    sections = [texte_nomenclature, victimes(t), auteurs(t), cumul(t)]
    texte = f"""# Ce qu'on peut déduire de la nomenclature et des données

> **Provisoire** : périmètre et rattachements non relus par un pénaliste. Les données de condamnation 2022-2024 sont provisoires, en partie estimées par le ministère.

Aucune valeur manquante n'est estimée ici. Chaque chiffre renvoie à sa cellule dans `deductions_chiffres.csv` ; les nombres de codes viennent de `config/perimetre.csv`. Contexte : [rapport complet](rapport.md).

| Niveau | Déduction |
| --- | --- |
| Établi | 1. La loi distingue finement les infractions, la publication les regroupe |
| Établi | 2. Une victime mineure enregistrée sur trois a moins de 10 ans |
| Établi | 3. Environ un tiers des condamnés, pour les faits les plus graves, sont mineurs |
| Établi | 4. Compter les condamnations sous-estime les infractions sanctionnées |
| Probable | 5. Des victimes mineures, dont des cas d'inceste, se cachent dans des lignes sans âge |
| Probable | 6. La ligne « autres atteintes aux mœurs » contient beaucoup d'exploitation |
| Impossible | 7. Ampleur réelle, taux de condamnation, récidive, volume des images |

## Établi

{chr(10).join(sections)}
## Probable

{indices(t)}
## Impossible avec ces sources

### 7. Ce qu'il ne faut pas chercher à déduire

- **L'ampleur réelle des violences** : seuls les faits enregistrés sont comptés.
- **Un taux de condamnation** : police, parquets et casier judiciaire ne suivent pas les mêmes personnes.
- **Le nombre d'affaires d'images, de sollicitation en ligne ou de prostitution de mineurs** : aucun chiffre isolé, aucun plafond démontrable.
- **La part de l'inceste** : des codes existent, aucun effectif n'est publié dans nos sources.
- **La récidive, le nombre de victimes par auteur, le lien entre auteur et victime** : absents des données utilisées.
- **L'effet d'une loi** : les dates coïncident parfois avec des variations, sans permettre d'en désigner la cause.

## Ce qui trancherait

Une seule publication lèverait la plupart de ces doutes : **les condamnations par code NATINF**, regroupées sur plusieurs années pour respecter le secret statistique. Voir [les lacunes de l'open data](../docs/lacunes.md).
"""
    return texte, list(t.base.citations.values())


def main() -> int:
    texte, chiffres = deduire(pl.read_parquet(FINAL / "faits.parquet"))
    (REPORTS / "deductions.md").write_text(texte, encoding="utf-8")
    with (REPORTS / "deductions_chiffres.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(chiffres[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(chiffres)
    print(f"deductions.md, {len(chiffres)} chiffres tracés")
    return 0


if __name__ == "__main__":
    sys.exit(main())
