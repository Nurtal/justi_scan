"""Figures statiques du rapport. Aucune donnée n'est lue ici : tout vient de src/analyze.py."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

ENCRE, SECOND, GRILLE, AXE, FOND = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#ffffff"
# Une couleur suit toujours la même entité.
VIOL, AGRESSION = "#257de0", "#f47230"
MINEUR, MAJEUR = "#00b894", "#6a4ce2"
ANNEES = {2022: "#84b9f3", 2023: "#338ced", 2024: "#1757ac"}
REFORMES = {2018: "loi 2018", 2021: "loi 2021", 2025: "loi 2025"}
MENTION = "Provisoire : rattachements non validés par un pénaliste. "

plt.rcParams.update({
    "font.family": ["Open Sans", "DejaVu Sans"], "font.size": 9, "text.color": ENCRE,
    "axes.edgecolor": AXE, "axes.labelcolor": SECOND, "xtick.color": SECOND,
    "ytick.color": SECOND, "figure.facecolor": FOND, "axes.facecolor": FOND,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "xtick.major.size": 0, "ytick.major.size": 0, "axes.axisbelow": True})


def nombre(v: float, decimales: int = 0) -> str:
    return f"{v:,.{decimales}f}".replace(",", "\u202f").replace(".", ",")


def terminer(fig, chemin: Path, titre: str, source: str, haut: float, bas: float) -> None:
    """Titre et source hors de la zone de tracé ; marges données en pouces."""
    h = fig.get_figheight()
    fig.subplots_adjust(top=1 - haut / h, bottom=bas / h)
    fig.text(0.02, 1 - 0.12 / h, titre, ha="left", va="top", fontsize=11, fontweight="bold")
    fig.text(0.02, 0.08 / h, MENTION + source, ha="left", va="bottom", fontsize=7, color=SECOND)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    # Sans date ni version : deux exécutions donnent le même fichier.
    fig.savefig(chemin, dpi=150, metadata={"Software": None})
    plt.close(fig)


def courbes(chemin, titre, source, panneaux, reformes=True, provisoires=()):
    """panneaux : [(titre, {nom: (couleur, {année: valeur})})]. Un trou n'est jamais relié."""
    fig, axes = plt.subplots(1, len(panneaux), figsize=(9.6 if len(panneaux) > 1 else 7.4, 3.7),
                             squeeze=False)
    for ax, (sous_titre, series) in zip(axes[0], panneaux):
        ax.set_title(sous_titre, loc="left", fontsize=9, color=SECOND, pad=20)
        toutes = sorted({a for _, s in series.values() for a in s})
        haut = max(v for _, s in series.values() for v in s.values()) * 1.12
        fins = sorted((s[max(s)], nom) for nom, (_, s) in series.items())
        # Deux fins de courbe trop proches : les étiquettes s'écartent de part et d'autre.
        serre = len(fins) == 2 and fins[1][0] - fins[0][0] < 0.14 * haut
        decalage = {fins[0][1]: -14, fins[1][1]: 6} if serre else {}
        for nom, (couleur, serie) in series.items():
            annees = sorted(serie)
            segments = [[annees[0]]]
            for a in annees[1:]:
                segments[-1].append(a) if a == segments[-1][-1] + 1 else segments.append([a])
            for seg in segments:
                seul = len(seg) == 1
                ax.plot(seg, [serie[a] for a in seg], color=couleur, lw=2, zorder=3,
                        marker="o" if seul else None, ms=5, solid_capstyle="round")
            fin = annees[-1]
            ax.plot([fin], [serie[fin]], "o", ms=8, color=couleur, mec=FOND, mew=2, zorder=4)
            etiquette = f"{nom}\n{nombre(serie[fin])}" if len(series) > 1 else nombre(serie[fin])
            ax.annotate(etiquette, (fin, serie[fin]), xytext=(8, decalage.get(nom, 0)),
                        textcoords="offset points", va="center", fontsize=8)
        ax.set_ylim(0, haut)
        marge = (toutes[-1] - toutes[0]) * (0.42 if len(panneaux) > 1 else 0.25)
        ax.set_xlim(toutes[0] - 0.3, toutes[-1] + marge)
        ax.grid(axis="y", color=GRILLE, lw=0.8)
        ax.yaxis.set_major_formatter(lambda v, _: nombre(v))
        pas = 1 if len(toutes) <= 4 else 2 if len(toutes) <= 12 else 5
        ax.set_xticks([a for a in range(toutes[0], toutes[-1] + 1) if (toutes[-1] - a) % pas == 0])
        for a in provisoires:
            ax.axvspan(a - 0.5, a + 0.5, color=GRILLE, alpha=0.5, lw=0, zorder=0)
        if reformes:
            for a, nom in REFORMES.items():
                if toutes[0] <= a <= toutes[-1]:
                    ax.axvline(a, color=SECOND, lw=1, ls=(0, (6, 4)), zorder=1)
                    nom = nom if len(toutes) <= 12 else str(a)
                    ax.annotate(nom, (a, 1), xycoords=("data", "axes fraction"), xytext=(0, 3),
                                textcoords="offset points", ha="center", fontsize=7, color=SECOND)
    fig.subplots_adjust(left=0.62 / fig.get_figwidth(), right=0.99, wspace=0.22)
    terminer(fig, chemin, titre, source, haut=0.95, bas=0.65)


def barres(chemin, titre, source, categories, series, unite=" %"):
    """series : {nom: (couleur, [valeurs])}, une barre fine par série et par catégorie."""
    n, k = len(categories), len(series)
    fig, ax = plt.subplots(figsize=(7.6, 0.5 * n + 1.75))
    maxi = max(v for _, vs in series.values() for v in vs)
    for i, (couleur, valeurs) in enumerate(series.values()):
        ys = [y + (i - (k - 1) / 2) * 0.36 for y in range(n)]
        ax.barh(ys, valeurs, height=0.32, color=couleur, zorder=3)
        for y, v in zip(ys, valeurs):
            ax.annotate(nombre(v, 1) + unite, (v, y), xytext=(4, 0), textcoords="offset points",
                        va="center", fontsize=8)
    ax.set_yticks(range(n), categories, color=ENCRE)
    ax.invert_yaxis()
    ax.set_xlim(0, maxi * 1.12)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.axvline(0, color=AXE, lw=1, zorder=4)
    fig.subplots_adjust(left=0.36, right=0.98)
    fig.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c, label=nom)
                        for nom, (c, _) in series.items()], ncols=k, frameon=False, loc="upper left",
               bbox_to_anchor=(0.01, 1 - 0.36 / fig.get_figheight()), fontsize=8, handlelength=1,
               handleheight=1)
    terminer(fig, chemin, titre, source, haut=0.8, bas=0.5)


def points(chemin, titre, source, groupes, panneaux, unite, maxi=None):
    """Une ligne par libellé, un point par année. groupes : [(groupe, [libellés])].

    panneaux : [(titre, {(libellé, année): valeur})] ; une valeur masquée n'a pas de point.
    """
    rangs, y, separateurs = {}, 0, []
    for groupe, libelles in groupes:
        separateurs.append((y, groupe))
        y += 1
        for libelle in libelles:
            rangs[libelle] = y
            y += 1
    fig, axes = plt.subplots(1, len(panneaux), figsize=(9.2, 0.32 * y + 1.75), sharey=True,
                             squeeze=False)
    for ax, (sous_titre, valeurs) in zip(axes[0], panneaux):
        ax.set_title(sous_titre, loc="left", fontsize=9, color=SECOND)
        for r in rangs.values():
            ax.axhline(r, color=GRILLE, lw=0.8, zorder=0)
        for annee, couleur in ANNEES.items():
            # Léger décalage vertical par année : aucun point n'en cache un autre.
            dy = (annee - 2023) * 0.2
            xs = [(valeurs[l, annee], r + dy) for l, r in rangs.items() if (l, annee) in valeurs]
            ax.scatter(*zip(*xs), s=42, color=couleur, edgecolor=FOND, lw=1.2, zorder=3 + annee)
        haut = maxi or max(valeurs.values()) * 1.1
        ax.set_xlim(-haut * 0.04, haut)
        ax.xaxis.set_major_locator(plt.MaxNLocator(4, integer=True))
        ax.xaxis.set_major_formatter(lambda v, _: nombre(v) + unite)
    axes[0][0].set_yticks(list(rangs.values()), list(rangs), color=ENCRE, fontsize=8)
    axes[0][0].set_ylim(y - 0.4, -0.6)
    fig.subplots_adjust(left=0.36, right=0.98, wspace=0.12)
    for r, groupe in separateurs:
        axes[0][0].annotate(groupe, (0, r), xycoords=("axes fraction", "data"), xytext=(-5, 0),
                            textcoords="offset points", ha="right", va="center", fontsize=8,
                            fontweight="bold", color=SECOND)
    fig.legend(handles=[Line2D([], [], marker="o", ls="", color=c, ms=7, label=str(a))
                        for a, c in ANNEES.items()], ncols=3, frameon=False, loc="upper left",
               bbox_to_anchor=(0.01, 1 - 0.36 / fig.get_figheight()), fontsize=8)
    terminer(fig, chemin, titre, source, haut=1.0, bas=0.65)
