"""Analyse descriptive provisoire : figures, rapport et table des chiffres cités.

Usage : python -m src.analyze
Lit data/final/ ; écrit reports/rapport.md, reports/resume.md,
reports/figures/ et reports/chiffres.csv.

Chaque nombre du rapport passe par `Base`, qui note sa cellule d'origine. Les seuls calculs
sont des parts et des évolutions à l'intérieur d'un même fichier. Une phrase qui dépend d'un
résultat est protégée par `verifier` : si la base change et la rend fausse, le script s'arrête.
"""

import csv
import sys

import polars as pl

from src import figures as fig
from src.collect import RACINE
from src.extract.fichiers import FICHIERS
from src.harmonize import norme

FINAL = RACINE / "data" / "final"
REPORTS = RACINE / "reports"
ANNEES = (2022, 2023, 2024)
PETIT_EFFECTIF = 100

ETUDE, REF_SEXE, REF_VIOLENCES = ("Victime mineure (étudié)", "Âge de la victime indéterminé",
                                  "Violences sur mineur (référence)")
# Nom court -> libellé publié.
CRIMES = [
    (ETUDE, {"Viol, moins de 15 ans": "Viol sur mineurs de moins de 15 ans"}),
    (REF_SEXE, {"Viol à plusieurs": "Viol commis par plusieurs personnes",
                "Viol, circ. aggravantes": "Viol avec circonstances aggravantes",
                "Viol par ascendant ou autorité": "Viol par ascendant ou personne ayant autorité",
                "Viol simple et autres": "Viol simple et autres"}),
    (REF_VIOLENCES, {"Violences criminelles": "CVV - Envers mineurs"}),
]
DELITS = [
    (ETUDE, {"Atteinte ou agression, aggravée":
             "Atteinte ou agression sexuelle sur mineur avec circonstances aggravantes",
             "Atteinte sans circ. aggravante":
             "Atteinte sexuelle sur mineur sans circonstance aggravante",
             "Autres atteintes aux mœurs": "Autres atteintes aux moeurs sur mineurs"}),
    (REF_SEXE, {"Agression sexuelle": "Agression sexuelle",
                "Agression, circ. aggravantes": "Agression sexuelle avec circonstances aggravantes",
                "Agression par ascendant ou autorité":
                "Agression sexuelle par ascendant ou personne ayant autorité"}),
    (REF_VIOLENCES, {"Violences, plus de 8 jours d'ITT":
                     "CVV envers mineur de moins de 15 ans avec incapacité > 8j"}),
]


class PhraseFausse(Exception):
    """Les données ne soutiennent plus une phrase du rapport."""


def titres_distincts():
    """Crimes et délits dans un même tableau : le titre du groupe dit lequel."""
    return [(f"{nature} : {g[0].lower()}{g[1:]}", l)
            for nature, groupes in (("Crimes", CRIMES), ("Délits", DELITS)) for g, l in groupes]


def verifier(condition: bool, phrase: str) -> None:
    if not condition:
        raise PhraseFausse(phrase)


class Base:
    """Accès aux valeurs, avec mémoire de tout ce qui est cité."""

    def __init__(self, faits: pl.DataFrame):
        self.lignes = {(l["fichier"], l["source_ref"]): l for l in faits.iter_rows(named=True)}
        self.index = {}
        for l in self.lignes.values():
            feuille = l["source_ref"].split("!")[0]
            cle = (l["fichier"], feuille, norme(l["libelle_source"]), l["modalite"],
                   l["indicateur"])
            if l["type_condamnation"] == "toutes":
                self.index.setdefault(cle, l)  # première colonne : toutes juridictions, tous âges
        self.citations = {}

    def ligne(self, extraction: str, ref: str) -> dict:
        return self.lignes[FICHIERS[extraction], ref]

    def cherche(self, annee, feuille, libelle, modalite="toutes", indicateur="effectif"):
        return self.index.get((FICHIERS[f"cond_annuel_{annee}"], feuille, norme(libelle),
                               modalite, indicateur))

    def note(self, usage: str, valeur: float, calcul: str, *lignes: dict) -> float:
        fichiers = {l["fichier"] for l in lignes}
        if len(fichiers) != 1:
            raise ValueError(f"{usage} : une valeur ne combine jamais deux fichiers")
        refs = " ; ".join(l["source_ref"] for l in lignes)
        self.citations[usage] = {"usage": usage, "valeur": round(valeur, 4), "calcul": calcul,
                                 "fichier": fichiers.pop(), "source_ref": refs}
        return valeur

    def valeur(self, usage: str, ligne: dict | None) -> float | None:
        if ligne is None or ligne["valeur"] is None:
            return None
        return self.note(usage, ligne["valeur"], "publié", ligne)

    def part(self, usage: str, partie: dict | None, tout: dict | None) -> float | None:
        if not partie or not tout or partie["valeur"] is None or not tout["valeur"]:
            return None
        return self.note(usage, 100 * partie["valeur"] / tout["valeur"],
                         "part : 100 × premier / second", partie, tout)

    def evolution(self, usage: str, debut: dict, fin: dict) -> float:
        return self.note(usage, 100 * (fin["valeur"] / debut["valeur"] - 1),
                         "évolution : 100 × (second / premier − 1)", debut, fin)


def n(v: float | None, decimales: int = 0, unite: str = "") -> str:
    return "n. p." if v is None else fig.nombre(v, decimales) + unite


def tableau(entetes: list[str], lignes: list[list[str]]) -> str:
    alignement = ["---"] + ["---:"] * (len(entetes) - 1)
    return "\n".join("| " + " | ".join(l) + " |" for l in [entetes, alignement, *lignes])


def etendue(valeurs) -> str:
    valeurs = [v for v in valeurs if v is not None]
    return f"de {n(min(valeurs), 1)} à {n(max(valeurs), 1, ' %')}"


def serie(base, faits, usage, **filtres) -> dict[int, float]:
    df = faits.filter([pl.col(c).is_null() if v is None else pl.col(c) == v
                       for c, v in filtres.items()] + [pl.col("annee").is_not_null()])
    resultat = {}
    for l in df.iter_rows(named=True):
        if l["annee"] in resultat:
            raise ValueError(f"{usage} : deux valeurs pour {l['annee']}")
        if l["valeur"] is not None:
            resultat[l["annee"]] = base.valeur(f"{usage}, {l['annee']}", l)
    return dict(sorted(resultat.items()))


def enregistrement(base, faits) -> str:
    def lire(unite, libelle, qui, age):
        autre = "auteur" if qui == "victime" else "victime"
        return serie(base, faits, f"{unite}, {libelle}, {qui} {age}",
                     source_id="ssmsi_caract", unite_compte=unite, libelle_source=libelle,
                     **{f"{qui}_age": age, f"{qui}_tranche_age": None, f"{autre}_age": "inconnu"})

    libelles = {"Viols et tentatives de viols": "Viols et tentatives",
                "Violences sexuelles": "Ensemble des violences sexuelles (viols inclus)"}
    for unite, qui, fichier, titre in (
            ("victime", "victime", "1_victimes.png",
             "Victimes enregistrées par la police et la gendarmerie, selon leur âge"),
            ("mis_en_cause", "auteur", "2_mis_en_cause.png",
             "Mis en cause selon leur propre âge (âge de la victime non publié)")):
        noms = ("Victimes mineures", "Victimes majeures") if qui == "victime" else (
            "Mis en cause mineurs", "Mis en cause majeurs")
        fig.courbes(REPORTS / "figures" / fichier, titre,
                    "Source : SSMSI, 2016-2025. France hors collectivités d'outre-mer.",
                    [(court, {noms[0]: (fig.MINEUR, lire(unite, lib, qui, "mineur")),
                              noms[1]: (fig.MAJEUR, lire(unite, lib, qui, "majeur"))})
                     for lib, court in libelles.items()])

    def ligne(libelle, age, annee):
        return faits.filter(
            (pl.col("source_id") == "ssmsi_caract") & (pl.col("unite_compte") == "victime")
            & (pl.col("libelle_source") == libelle) & (pl.col("victime_age") == age)
            & pl.col("victime_tranche_age").is_null() & (pl.col("annee") == annee)
        ).row(0, named=True)

    lignes, parts, hausses = [], [], []
    for lib in libelles:
        for age in ("mineur", "majeur"):
            debut, fin = ligne(lib, age, 2016), ligne(lib, age, 2025)
            h = base.evolution(f"évolution 2016-2025, {lib}, victime {age}", debut, fin)
            hausses.append(h)
            lignes.append([f"{lib}, victimes {age}es", n(debut["valeur"]), n(fin["valeur"]),
                           n(h, 0, " %")])
        parts.append([base.part(f"part des mineurs parmi les victimes, {lib}, {a}",
                                ligne(lib, "mineur", a), ligne(lib, "ensemble", a))
                      for a in (2016, 2025)])
    verifier(min(hausses) > 100, "tous les effectifs de victimes ont plus que doublé")
    return f"""## 1. Enregistrement par la police et la gendarmerie

![Victimes enregistrées](figures/1_victimes.png)

{tableau(["Victimes enregistrées", "2016", "2025", "Évolution"], lignes)}

Les quatre effectifs ont plus que doublé entre 2016 et 2025. Les mineurs représentent {n(parts[0][0], 1)} % des victimes de viols et tentatives enregistrées en 2016, et {n(parts[0][1], 1)} % en 2025. Pour l'ensemble des violences sexuelles, c'est {n(parts[1][0], 1)} % puis {n(parts[1][1], 1)} %.

Ce sont des faits **enregistrés**. Une hausse peut venir de faits plus nombreux, de signalements plus fréquents, de faits anciens signalés plus tard ou de définitions élargies. Ces données ne permettent pas de les distinguer.

![Mis en cause](figures/2_mis_en_cause.png)

La figure 2 compte des **mis en cause**, et l'âge est le leur. La source ne dit pas si leurs victimes sont mineures : elle est donnée comme contexte.
"""


def orientation(base, faits) -> str:
    v = lambda ref: base.valeur(f"Infostat 205, {ref}", base.ligne("infostat_205", ref))
    commun = dict(source_id="infostat_205", etape="orientation", modalite="toutes",
                  indicateur="effectif", auteur_age="ensemble")
    viol = serie(base, faits, "mis en cause orientés, viol sur mineur",
                 libelle_source="Viol sur mineur", **commun)
    agression = serie(base, faits, "mis en cause orientés, agression sexuelle sur mineur",
                      libelle_source="Agression sexuelle sur mineur", **commun)
    fig.courbes(REPORTS / "figures" / "3_orientations.png",
                "Personnes mises en cause dont l'affaire a été traitée par les parquets",
                "Zone grise : 2024 provisoire. Source : Infostat Justice 205 (corrigé), figure 1.",
                [("Victimes mineures, auteurs de tous âges",
                  {"Viol": (fig.VIOL, viol), "Agression sexuelle": (fig.AGRESSION, agression)})],
                provisoires=(2024,))
    non_p = [base.part(f"part non poursuivable, mis en cause {age}s",
                       base.ligne("infostat_205", f"F3!{c}5"), base.ligne("infostat_205", f"F3!{c}4"))
             for c, age in (("C", "majeur"), ("D", "mineur"))]
    etapes = [("Classées car infraction insuffisamment caractérisée (% des non poursuivables)", 7, 8),
              ("Réponse pénale (% des poursuivables)", 11, 13),
              ("Poursuites (% des réponses pénales)", 13, 15),
              ("Mesures alternatives (% des réponses pénales)", 12, 14),
              ("Saisine du juge d'instruction (% des poursuites)", 14, 16)]
    lignes = [[nom, n(v(f"F5!B{a}"), 1), n(v(f"F5!C{a}"), 1), n(v(f"F8!B{b}"), 1),
               n(v(f"F8!E{b}"), 1)] for nom, a, b in etapes]
    verifier(all(x > 60 for x in non_p), "plus de six personnes sur dix non poursuivables")
    return f"""## 2. Orientation par les parquets

![Orientations](figures/3_orientations.png)

De 2017 à 2024, {n(non_p[0], 1)} % des personnes majeures et {n(non_p[1], 1)} % des personnes mineures mises en cause sont considérées comme **non poursuivables** (viol et agression sexuelle sur mineur réunis). « Non poursuivable » est une catégorie juridique : elle ne signifie ni que les faits n'ont pas eu lieu, ni qu'ils ont eu lieu.

Pourcentages publiés, cumul 2017-2024, victimes mineures :

{tableau(["", "Viol, auteurs majeurs", "Agression, auteurs majeurs", "Viol, auteurs mineurs", "Agression, auteurs mineurs"], lignes)}

Chaque pourcentage a son propre dénominateur : ils ne s'additionnent pas de haut en bas. Aucune source réunie ici ne donne la même information pour les victimes majeures : **aucune comparaison n'est possible à cette étape**.
"""


def condamnations(base, faits) -> str:
    commun = dict(source_id="infostat_205", etape="condamnation", indicateur="effectif",
                  auteur_age="majeur")
    viol = serie(base, faits, "majeurs condamnés, viol sur mineur",
                 libelle_source="Viol sur mineur", **commun)
    agression = serie(base, faits, "majeurs condamnés, agression sexuelle sur mineur",
                      libelle_source="Agression sexuelle sur mineur", **commun)
    fig.courbes(REPORTS / "figures" / "4_condamnations_majeurs.png",
                "Condamnations de personnes majeures",
                "Zone grise : 2022 semi-définitif, 2023 provisoire. Source : Infostat 205, figure 6.",
                [("Victimes mineures, infraction principale",
                  {"Viol": (fig.VIOL, viol), "Agression sexuelle": (fig.AGRESSION, agression)})],
                provisoires=(2022, 2023))
    lignes = []
    for groupe, libelles in titres_distincts():
        lignes.append([f"**{groupe}**", "", "", ""])
        for court, publie in libelles.items():
            valeurs = [base.valeur(f"condamnations, {court}, {a}", base.cherche(a, "1", publie))
                       for a in ANNEES]
            petit = any(x is not None and x < PETIT_EFFECTIF for x in valeurs)
            lignes.append([court + (" †" if petit else ""), *map(n, valeurs)])
    contexte = [serie(base, faits, f"série longue, {nom}", source_id="cond_infractions",
                      categorie_id=cat) for nom, cat in (("viols", "viol_toutes_victimes"),)]
    fig.courbes(REPORTS / "figures" / "5_viols_1990_2023.png",
                "Contexte : condamnations pour viol, toutes victimes confondues",
                "Années manquantes non reliées. Zone grise : non définitif.\n"
                "Champ sans les collectivités d'outre-mer dès 2018. Source : SSER, 1990-2023.",
                [("Infraction principale", {"Viols": (fig.VIOL, contexte[0])})],
                provisoires=(2022, 2023))
    mineurs = [base.valeur(f"Infostat 205, F9!{c}5", base.ligne("infostat_205", f"F9!{c}5"))
               for c in "CD"]
    return f"""## 3. Condamnations

![Condamnations de majeurs](figures/4_condamnations_majeurs.png)

En 2023, {n(viol[2023])} condamnations de majeurs pour viol sur mineur et {n(agression[2023])} pour agression sexuelle sur mineur (provisoire). S'y ajoutent, en cumul de 2017 à 2023, {n(mineurs[0])} condamnations de **mineurs** pour viol sur mineur et {n(mineurs[1])} pour agression sexuelle sur mineur.

Classeurs annuels, auteurs de tous âges, éditions provisoires :

{tableau(["Condamnations, infraction principale", "2022", "2023", "2024"], lignes)}

† Moins de {PETIT_EFFECTIF} condamnations au moins une année : de petites variations y pèsent lourd. « n. p. » : non publié (secret statistique).

**Ne pas lire 2023-2024 comme une hausse établie** pour les viols. L'écart touche les cinq lignes, apparaît entre deux éditions provisoires, et reste inexpliqué (`docs/audit.md`, 4.1).

![Viols 1990-2023](figures/5_viols_1990_2023.png)

La série longue ne distingue pas l'âge des victimes. Elle ne dit **rien** des mineurs et n'est pas prolongée avec 2024.
"""


def parts_peines(base, groupes, feuille, modalites):
    valeurs = {m: {} for m in modalites}
    for _, libelles in groupes:
        for court, publie in libelles.items():
            for a in ANNEES:
                tout = base.cherche(a, feuille, publie)
                for m in modalites:
                    p = base.part(f"tableau {feuille}, {court}, {m}, {a}",
                                  base.cherche(a, feuille, publie, m), tout)
                    if p is not None:
                        valeurs[m][court, a] = p
    return valeurs


def tableau_parts(groupes, valeurs, noms):
    lignes = []
    for groupe, libelles in groupes:
        lignes.append([f"**{groupe}**"] + [""] * len(noms))
        for court in libelles:
            lignes.append([court] + [" / ".join(n(valeurs[m].get((court, a)), 1) for a in ANNEES)
                                     for m in noms])
    return tableau(["En %, 2022 / 2023 / 2024", *noms.values()], lignes)


def peines(base, faits) -> str:
    v = lambda ref: base.valeur(f"Infostat 205, {ref}", base.ligne("infostat_205", ref))
    noms = ["Réclusion ou emprisonnement ferme", "Sursis partiel probatoire", "Sursis partiel simple",
            "Sursis total probatoire", "Sursis total simple"]
    parts = {nom: (couleur, [v(f"F7!{c}{r}") for r in range(5, 10)])
             for nom, couleur, c in (("Viol sur mineur", fig.VIOL, "E"),
                                     ("Agression sexuelle sur mineur", fig.AGRESSION, "F"))}
    fig.barres(REPORTS / "figures" / "6_peines_majeurs.png",
               "Peines des majeurs condamnés, victimes mineures, 2017-2023",
               "Hors dispenses de peine ; « autres peines » non représentées. Source : Infostat 205, fig. 7.",
               noms, parts)
    medianes = [[nom, *(n(v(f"F11!{c}{r}")) for r in rangs for c in "BCD")] for nom, rangs in (
        ("Viol sur mineur", (6,)), ("Agression sexuelle sur mineur", (10,)))]

    noms_c = {"reclusion": "Réclusion", "emprisonnement_ferme": "Prison, tout ferme",
              "emprisonnement_sursis_partiel": "Sursis partiel",
              "emprisonnement_sursis_total": "Sursis total"}
    crimes = parts_peines(base, CRIMES, "6", noms_c)
    source = "Point absent : valeur masquée ou non publiée. Source : SSER, condamnations 2022-2024, "
    fig.points(REPORTS / "figures" / "7_peines_crimes.png",
               "Crimes : part de chaque peine dans les condamnations",
               source + "tableau 6.\nAuteurs de tous âges, mineurs compris.",
               [(g, list(l)) for g, l in CRIMES],
               [(nom, crimes[m]) for m, nom in noms_c.items()], " %", 90)
    noms_d = {m: nom for m, nom in noms_c.items() if m != "reclusion"}
    delits = parts_peines(base, DELITS, "6A", noms_d)
    fig.points(REPORTS / "figures" / "8_peines_delits.png",
               "Délits jugés au tribunal correctionnel : part de chaque peine",
               source + "tableau 6A.\nTribunal correctionnel : auteurs majeurs, hors appels.",
               [(g, list(l)) for g, l in DELITS],
               [(nom, delits[m]) for m, nom in noms_d.items()], " %", 80)

    etudie = "Viol, moins de 15 ans"
    refs = CRIMES[1][1]
    rec = [crimes["reclusion"][etudie, a] for a in ANNEES]
    rec_refs = [crimes["reclusion"].get((c, a)) for c in refs for a in ANNEES]
    connues = [x for x in rec_refs if x is not None]
    verifier(min(connues) < min(rec) and max(rec) < max(connues),
             "la réclusion pour viol sur mineur est dans la plage des autres viols")
    sursis = [crimes["emprisonnement_sursis_total"][etudie, a] for a in ANNEES]
    sursis_refs = [x for c in refs for a in ANNEES
                   if (x := crimes["emprisonnement_sursis_total"].get((c, a))) is not None]
    verifier(min(sursis) > max(sursis_refs), "sursis total plus fréquent que pour les autres viols")
    # Part des auteurs mineurs : la juridiction, seule information disponible pour les crimes.
    def mineurs(court, publie, modalite="toutes"):
        return [base.part(f"part des juridictions pour mineurs, {court}, {modalite}, {a}",
                          base.cherche(a, "6B", publie, modalite),
                          base.cherche(a, "6", publie, modalite)) for a in ANNEES]
    publie = CRIMES[0][1][etudie]
    part_min = mineurs(etudie, publie)
    sursis_min = mineurs(etudie, publie, "emprisonnement_sursis_total")
    verifier(min(sursis_min) > 95, "sursis total prononcé presque toujours par ces juridictions")
    reunion = mineurs("Viol à plusieurs", refs["Viol à plusieurs"])
    autres_min = [x for c, p in refs.items() if c != "Viol à plusieurs"
                  for x in mineurs(c, p) if x is not None]
    verifier(max(autres_min) < min(part_min) and max(part_min) < min(reunion),
             "part des juridictions pour mineurs : entre le viol à plusieurs et les autres")

    ferme = delits["emprisonnement_ferme"]
    plage = lambda libelles: [ferme.get((c, a)) for c in libelles for a in ANNEES]
    e, r, viol_ = (plage(DELITS[i][1]) for i in range(3))
    rc = [x for x in r if x is not None]
    ec = [x for x in e if x is not None]
    verifier(min(rc) < min(ec) and max(ec) < max(rc), "délits étudiés dans la plage des agressions")
    verifier(max(x for x in viol_ if x is not None) < min(ec), "violences sous les délits étudiés")
    return f"""## 4. Structure des peines

### 4.1 Victimes mineures, auteurs majeurs, 2017-2023

![Peines des majeurs](figures/6_peines_majeurs.png)

Pour les majeurs condamnés, la réclusion ou l'emprisonnement entièrement ferme représente {n(parts["Viol sur mineur"][1][0], 1)} % des peines pour viol sur mineur, et {n(parts["Agression sexuelle sur mineur"][1][0], 1)} % pour agression sexuelle sur mineur. Le premier est un crime, le second un délit : les peines encourues ne sont pas les mêmes.

Quanta médians, en mois :

{tableau(["Auteurs majeurs", "Partie ferme", "Sursis partiel", "Sursis total"], medianes)}

### 4.2 Crimes : comparaison aux groupes de référence, 2022-2024

![Peines, crimes](figures/7_peines_crimes.png)

{tableau_parts(CRIMES, crimes, noms_c)}

- **Réclusion** : {etendue(rec)} des condamnations pour viol sur mineur de moins de 15 ans selon l'année. Pour les autres libellés de viol, les valeurs publiées vont {etendue(rec_refs)} : la catégorie étudiée est à l'intérieur de cette plage.
- **Sursis total** : {etendue(sursis)}, contre {etendue(sursis_refs)} pour les autres libellés de viol. C'est l'écart observé le plus net.
- **D'où vient ce sursis total** : pour le viol sur mineur de moins de 15 ans, {etendue(sursis_min)} des sursis totaux sont prononcés par des **juridictions pour mineurs**. Elles jugent les personnes mineures au moment des faits, et parfois leurs coaccusés majeurs. Ces juridictions ne représentent pourtant que {etendue(part_min)} des condamnations de ce libellé. L'écart de sursis vient donc presque entièrement des condamnations prononcées par ces juridictions, où d'autres règles de peine s'appliquent.
- **Composition des groupes** : ces juridictions pèsent {etendue(reunion)} pour le viol commis à plusieurs, et {etendue(autres_min)} pour les autres libellés de viol quand la valeur est publiée. Les libellés ne se comparent donc pas à âge d'auteur égal, et le secret statistique empêche de refaire le calcul pour les seuls majeurs.

### 4.3 Délits : comparaison au tribunal correctionnel, 2022-2024

![Peines, délits](figures/8_peines_delits.png)

{tableau_parts(DELITS, delits, noms_d)}

- **Emprisonnement entièrement ferme** : {etendue(e)} pour les trois libellés étudiés, {etendue(r)} pour les agressions sexuelles dont l'âge de la victime est indéterminé, {etendue(viol_)} pour les violences sur mineur avec plus de 8 jours d'incapacité.
- Les libellés étudiés sont à l'intérieur de la plage des agressions sexuelles, et au-dessus de celle des violences.
- Le groupe « âge indéterminé » peut contenir des victimes mineures : cette comparaison n'oppose pas mineurs et majeurs.
"""


def durees(base, faits) -> str:
    def moyennes(groupes, feuille, modalite, indicateur="duree_moyenne"):
        resultat = {}
        for _, libelles in groupes:
            for court, publie in libelles.items():
                for a in ANNEES:
                    x = base.valeur(f"tableau {feuille}, {indicateur}, {court}, {a}",
                                    base.cherche(a, feuille, publie, modalite, indicateur))
                    if x is not None:
                        resultat[court, a] = x
        return resultat

    reclusion = moyennes(CRIMES, "8", "reclusion_hors_perpetuite")
    ferme = moyennes(DELITS, "13", "emprisonnement_ferme_ou_partie_ferme")
    groupes = [(g, list(l)) for g, l in CRIMES]
    fig.points(REPORTS / "figures" / "9_duree_reclusion.png",
               "Crimes : durée moyenne de réclusion, hors perpétuité",
               "Moyennes, pas des médianes. Source : SSER, condamnations 2022-2024, tableau 8.",
               groupes, [("En mois", reclusion)], "")
    fig.points(REPORTS / "figures" / "10_duree_ferme_delits.png",
               "Délits : durée moyenne ferme de l'emprisonnement",
               "Moyennes, partie ferme seulement. Source : SSER, condamnations 2022-2024, tableau 13.",
               [(g, list(l)) for g, l in DELITS], [("En mois", ferme)], "")

    def lignes(groupes, valeurs, dec=1):
        sortie = []
        for g, libelles in groupes:
            sortie.append([f"**{g}**", "", "", ""])
            sortie += [[c, *(n(valeurs.get((c, a)), dec) for a in ANNEES)] for c in libelles]
        return sortie
    e = [reclusion["Viol, moins de 15 ans", a] for a in ANNEES]
    r = [reclusion[c, a] for c in CRIMES[1][1] for a in ANNEES if (c, a) in reclusion]
    verifier(min(r) < min(e) and max(e) <= max(r) + 1, "durées de réclusion proches")
    agg = [ferme["Atteinte ou agression, aggravée", a] for a in ANNEES]
    ref = [ferme["Agression, circ. aggravantes", a] for a in ANNEES]
    verifier(all(x > y for x, y in zip(agg, ref)), "durée ferme plus longue, chaque année")
    amendes, nombre_amendes = {}, {}
    for court, publie in DELITS[0][1].items():
        for a in ANNEES:
            for cible, ind in ((amendes, "amende_moyenne"), (nombre_amendes, "effectif")):
                cible[court, a] = base.valeur(f"tableau 14, {ind}, {court}, {a}",
                                              base.cherche(a, "14", publie, "amende_ferme", ind))
    proc = moyennes([*CRIMES, *DELITS], "4", "toutes", "duree_moyenne_procedure")
    return f"""## 5. Durées et amendes

### 5.1 Crimes : réclusion

![Réclusion](figures/9_duree_reclusion.png)

{tableau(["Durée moyenne, en mois", "2022", "2023", "2024"], lignes(CRIMES, reclusion))}

La durée moyenne pour viol sur mineur de moins de 15 ans va de {n(min(e), 1)} à {n(max(e), 1)} mois, contre {n(min(r), 1)} à {n(max(r), 1)} mois pour les autres libellés de viol. Elle ne porte que sur les condamnations à la réclusion, soit environ la moitié d'entre elles.

### 5.2 Délits : emprisonnement ferme ou en partie ferme

![Durée ferme, délits](figures/10_duree_ferme_delits.png)

{tableau(["Durée moyenne ferme, en mois", "2022", "2023", "2024"], lignes(DELITS, ferme))}

Chaque année, la durée moyenne est plus longue pour l'atteinte ou l'agression sexuelle **aggravée sur mineur** ({n(agg[0], 1)}, {n(agg[1], 1)} puis {n(agg[2], 1)} mois) que pour l'agression sexuelle aggravée d'âge indéterminé ({n(ref[0], 1)}, {n(ref[1], 1)} puis {n(ref[2], 1)} mois). La gravité des faits, les antécédents et l'âge des auteurs ne sont pas observés.

Ces moyennes ne se comparent pas aux médianes de la section 4.1.

### 5.3 Amendes

{tableau(["Amendes fermes, délits étudiés", *(f"{a} : nombre / montant moyen (€)" for a in ANNEES)],
         [[c, *(f"{n(nombre_amendes[c, a])} / {n(amendes[c, a])}" for a in ANNEES)] for c in DELITS[0][1]])}

Les amendes sont rares et leur montant moyen varie fortement d'une année à l'autre. Avec si peu de cas, quelques montants suffisent à le déplacer : aucune évolution n'est commentée.

### 5.4 Délai entre les faits et la condamnation

{tableau(["Durée moyenne, en mois", "2022", "2023", "2024"], lignes(titres_distincts(), proc))}

Les condamnations d'une année portent donc souvent sur des faits commis plusieurs années plus tôt. C'est une raison de plus de ne pas les rapporter aux faits enregistrés la même année.
"""


ENTETE = """# Du signalement à la peine : analyse descriptive

> **Version provisoire.** Le périmètre et les rattachements n'ont pas été relus par un pénaliste, et l'échantillon de valeurs n'a pas été vérifié à la main. Ne pas citer ces résultats comme définitifs.

Fichier généré par `python -m src.analyze`. Ne pas modifier à la main. Chaque chiffre est retrouvable dans `reports/chiffres.csv`, avec son fichier et sa cellule d'origine.

## L'essentiel

{essentiel}

## Comment lire ce rapport

- Chaque section repose sur une source et une unité de compte. Les personnes comptées ne sont pas les mêmes d'une section à l'autre : **aucun taux de passage** ne peut en être tiré.
- Un « écart observé » est une différence entre deux nombres publiés. Il ne dit rien de sa cause.
- Aucun libellé de condamnation ne désigne une victime majeure. La référence est donc « âge de la victime indéterminé », et peut contenir des mineurs.
- « Viol sur mineurs de moins de 15 ans » ne couvre pas les 15-17 ans, et inclut des faits de proxénétisme aggravé (rapport 2024, annexe 3).
- Les lignes pointillées des figures situent les lois du 3 août 2018, du 21 avril 2021 et du 6 novembre 2025. Aucun effet ne leur est attribué.
- Aucune p-valeur n'est calculée : ce sont des comptages administratifs, pas un échantillon.
"""

LIMITES = """## 6. Limites

- Les faits non signalés sont invisibles.
- Les condamnations d'une année portent souvent sur des faits bien plus anciens.
- Les écarts peuvent refléter la gravité, la preuve, les antécédents ou l'âge de l'auteur, non observés ici.
- Une requalification peut faire passer une affaire d'une catégorie à une autre.
- Les définitions légales et les règles d'enregistrement ont changé au cours de la période.
- Seule l'infraction principale est retenue dans les condamnations.
- Des valeurs sont masquées par le secret statistique. Elles ne sont ni estimées ni déduites.
- Les données de condamnation 2022 à 2024 sont des éditions provisoires. Le ministère indique que 18 %, 17 % et 22 % des données ont été estimées, respectivement.

Ce que l'open data ne permet pas de dire : [docs/lacunes.md](../docs/lacunes.md). Changements de définition : `config/ruptures_series.csv`. Erreurs relevées dans les fichiers publiés : [docs/anomalies_sources.md](../docs/anomalies_sources.md).

## Sources

- SSMSI, caractéristiques des victimes et des mis en cause, 2016-2025, data.gouv.fr, Licence Ouverte 2.0.
- Ministère de la justice, SSER : Infostat Justice n° 205, version corrigée, et son tableur ; condamnations en 2022, 2023 et 2024 ; condamnations selon l'infraction principale, 1990-2023. Licence à vérifier.
"""

ESSENTIEL = """- **Enregistrement** : les victimes mineures de violences sexuelles enregistrées passent de {v16} en 2016 à {v25} en 2025. On ne peut pas dire si les faits ont augmenté ou s'ils sont davantage signalés.
- **Orientation** : {np} % des majeurs mis en cause pour viol ou agression sexuelle sur mineur entre 2017 et 2024 sont considérés comme non poursuivables.
- **Peines des majeurs, 2017-2023** : {fv} % de peines entièrement fermes pour viol sur mineur, {fa} % pour agression sexuelle sur mineur.
- **Comparaison** : la part de réclusion pour viol sur mineur de moins de 15 ans est dans la plage des autres libellés de viol. Le sursis total y est plus fréquent, mais il est prononcé presque toujours par des juridictions pour mineurs, qui ne prononcent qu'environ un tiers des condamnations.
- **Limite principale** : aucune source réunie ici ne permet de comparer victimes mineures et victimes majeures pour les condamnations."""


def resumer(chiffres: list[dict]) -> str:
    """Version courte. N'utilise que des chiffres déjà cités, donc déjà tracés."""
    c = {l["usage"]: l["valeur"] for l in chiffres}
    sexuelles = "Violences sexuelles"
    part = c[f"part des mineurs parmi les victimes, {sexuelles}, 2025"]
    victimes = c[f"victime, {sexuelles}, victime mineur, 2025"]
    hausse, hausse_majeurs = (c[f"évolution 2016-2025, {sexuelles}, victime {age}"]
                              for age in ("mineur", "majeur"))
    non_p = c["part non poursuivable, mis en cause majeurs"]
    insuffisant = [c[f"Infostat 205, F5!{col}7"] for col in "BC"]
    viol, agression = c["Infostat 205, F7!E5"], c["Infostat 205, F7!F5"]
    delai = c["tableau 4, duree_moyenne_procedure, Viol, moins de 15 ans, 2024"]
    delai_simple = c["tableau 4, duree_moyenne_procedure, Viol simple et autres, 2024"]
    juges = c["part des juridictions pour mineurs, Viol, moins de 15 ans, toutes, 2024"]
    verifier(55 < part < 60, "près de 6 victimes sur 10 sont mineures")
    verifier(abs(hausse - hausse_majeurs) < 5, "hausse presque identique chez les majeurs")
    verifier(60 < non_p < 66.7, "plus de 6 mis en cause sur 10 non poursuivables")
    verifier(all(73 < x < 77 for x in insuffisant), "environ trois fois sur quatre")
    verifier(96 <= delai < 102, "plus de 8 ans")
    verifier(31 < juges < 35, "environ une condamnation sur trois")
    return f"""# Violences sexuelles sur mineurs : 7 chiffres clés

> **Provisoire** : catégories non relues par un pénaliste, chiffres non vérifiés à la main. Chaque chiffre est à citer avec son explication. Détails : [rapport complet](rapport.md).

## {n(part, 1)} %
**des victimes de violences sexuelles enregistrées en 2025 sont mineures.**

Près de 6 sur 10, soit {n(victimes)} mineurs enregistrés par la police et la gendarmerie. Les faits jamais signalés n'y figurent pas.

## +{n(hausse)} %
**de victimes mineures enregistrées entre 2016 et 2025.**

La hausse est presque la même pour les victimes majeures (+{n(hausse_majeurs)} %). On ne sait pas si les faits augmentent, s'ils sont davantage signalés, ou les deux.

## {n(non_p, 1)} %
**des majeurs mis en cause pour viol ou agression sexuelle sur mineur sont classés « non poursuivables » (2017-2024).**

Environ trois fois sur quatre, le motif est une infraction « insuffisamment caractérisée » : les éléments réunis ne suffisent pas pour poursuivre. Cela ne prouve ni que les faits ont eu lieu, ni qu'ils n'ont pas eu lieu.

## {n(viol, 1)} % contre {n(agression, 1)} %
**de peines entièrement fermes pour les majeurs condamnés : viol sur mineur, puis agression sexuelle sur mineur (2017-2023).**

Le viol est un crime, l'agression sexuelle un délit : la loi ne prévoit pas les mêmes peines. Le second chiffre ne veut pas dire que les autres condamnés échappent tous à la prison : une partie reçoit une peine mixte, ferme et avec sursis.

## Plus de 8 ans
**en moyenne entre les faits et la condamnation, pour un viol sur mineur de moins de 15 ans (2024).**

Exactement {n(delai, 1)} mois, contre {n(delai_simple, 1)} pour les viols « simples et autres ». Ce délai comprend le temps écoulé avant le signalement : il ne mesure pas la seule durée de la justice.

## 1 sur 3
**des condamnations pour viol sur mineur de moins de 15 ans est prononcée par une juridiction pour mineurs (2024).**

Exactement {n(juges, 1)} %. Dans ces affaires, l'auteur est le plus souvent lui-même mineur au moment des faits. D'autres règles de peine s'appliquent, ce qui change fortement les moyennes.

## 0
**chiffre isolé, dans les sources réunies, sur la pédopornographie, la corruption de mineur ou le proxénétisme de mineurs.**

Ces infractions sont fondues dans des catégories plus larges. Leur traitement pénal ne peut donc pas être suivi : voir les [lacunes de l'open data](../docs/lacunes.md).

---

## À ne pas en conclure

- **« X % des plaintes finissent en condamnation »** : les sources ne suivent pas les mêmes personnes. Ce taux n'est pas calculable.
- **« Les victimes mineures sont moins bien défendues que les majeures »**, ou l'inverse : les condamnations ne permettent pas cette comparaison.
- **« Les condamnations pour viol ont bondi en 2024 »** : la hausse entre les éditions 2023 et 2024 est inexpliquée.

Sources : SSMSI (victimes enregistrées, 2016-2025) ; ministère de la justice, Infostat Justice n° 205 corrigé et condamnations 2024 (provisoires, 22 % des données estimées). Origine de chaque chiffre : `chiffres.csv`.
"""


def analyser(faits: pl.DataFrame) -> tuple[str, list[dict]]:
    base = Base(faits)
    corps = [f(base, faits) for f in (enregistrement, orientation, condamnations, peines, durees)]
    c = {u: l["valeur"] for u, l in base.citations.items()}
    victimes = "victime, Violences sexuelles, victime mineur, "
    essentiel = ESSENTIEL.format(
        v16=n(c[victimes + "2016"]), v25=n(c[victimes + "2025"]),
        np=n(c["part non poursuivable, mis en cause majeurs"], 1),
        fv=n(c["Infostat 205, F7!E5"], 1), fa=n(c["Infostat 205, F7!F5"], 1))
    rapport = "\n".join([ENTETE.format(essentiel=essentiel), *corps, LIMITES])
    return rapport, list(base.citations.values())


def main() -> int:
    rapport, chiffres = analyser(pl.read_parquet(FINAL / "faits.parquet"))
    (REPORTS / "rapport.md").write_text(rapport, encoding="utf-8")
    (REPORTS / "resume.md").write_text(resumer(chiffres), encoding="utf-8")
    with (REPORTS / "chiffres.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(chiffres[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(chiffres)
    print(f"rapport.md, {len(chiffres)} chiffres tracés, "
          f"{len(list((REPORTS / 'figures').glob('*.png')))} figures")
    return 0


if __name__ == "__main__":
    sys.exit(main())
