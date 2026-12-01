"""Figures et sorties du compte rendu TD4.

Lancer depuis la racine du dépôt (≈ 2 à 3 minutes) :
    pip install numpy matplotlib
    python -m td4.experiences

Images -> td4/figures/, chiffres -> td4/sorties/.
"""
import contextlib
import io
import os
import statistics
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI))

from td4 import aco_sac_a_dos as ACO  # noqa: E402
from td4 import exercice1_schemas as EX1  # noqa: E402
from td4 import exercice3_pso as EX3  # noqa: E402
from td4 import pso_sac_a_dos as PSO  # noqa: E402
from td4.sac_a_dos import INSTANCE_50, glouton, programmation_dynamique  # noqa: E402

FIG = os.path.join(ICI, "figures")
OUT = os.path.join(ICI, "sorties")
os.makedirs(FIG, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

BLEU, ORANGE, VERT, ROUGE, GRIS = "#2F6DB5", "#E08A1E", "#3A9E5C", "crimson", "#8A93A3"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.dpi": 110})
NB_GRAINES = 20


def sauver(fig, nom):
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, nom), dpi=160)
    plt.close(fig)
    print("  figure :", nom)


# ================================================================ exercice 1
def figure_schemas(log):
    sim = EX1.simuler()
    noms = list(EX1.SCHEMAS)
    r = {n: EX1.borne_schema(EX1.SCHEMAS[n]) for n in noms}
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    x = np.arange(len(noms))
    w = 0.2
    series = [("génération 0", [r[n]["m"] for n in noms], GRIS),
              ("après sélection seule", [r[n]["apres_selection"] for n in noms], ORANGE),
              ("borne du théorème", [r[n]["borne"] for n in noms], BLEU),
              ("simulation (200 000 essais)", [sim[n] for n in noms], VERT)]
    for k, (lab, vals, c) in enumerate(series):
        b = ax.bar(x + (k - 1.5) * w, vals, w, label=lab, color=c)
        for rect, v in zip(b, vals):
            ax.text(rect.get_x() + w / 2, v + 0.03, f"{v:.2f}", ha="center", fontsize=8)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{n} = {EX1.SCHEMAS[n]}" for n in noms])
    ax.set_ylabel("nombre d'instances")
    ax.legend(fontsize=8, frameon=False, ncol=2, loc="upper right")
    ax.set_ylim(0, 3.2)
    ax.set_title("Exercice 1 — la borne de Holland face à une vraie génération", fontweight="bold")
    sauver(fig, "ex1_schemas.png")
    for n in noms:
        log.append(f"{n}: borne {r[n]['borne']:.4f}  simulation {sim[n]:.4f}")


# ================================================================ exercice 3
def figure_iteration_un():
    xs = np.linspace(-5, 5, 400)
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.9), sharey=True)
    for ax, r in zip(axes, (1.0, 0.5)):
        ax.plot(xs, EX3.f(xs), color=GRIS, lw=1.5)
        ax.axvline(2, color=ROUGE, lw=0.8, ls=":")
        _, lignes, _ = EX3.iteration_un([2.0, 4.0, -1.0], r, r)
        for i, (l, c) in enumerate(zip(lignes, (BLEU, ORANGE, VERT)), 1):
            ax.plot(l["x0"], l["f0"], "o", color=c, ms=8, mfc="white", mew=2)
            ax.plot(l["x1"], l["f1"], "o", color=c, ms=8)
            if l["x0"] != l["x1"]:
                ax.annotate("", xy=(l["x1"], l["f1"]), xytext=(l["x0"], l["f0"]),
                            arrowprops={"arrowstyle": "-|>", "color": c, "lw": 1.3,
                                        "connectionstyle": "arc3,rad=-0.25"})
            ax.text(l["x0"] + 0.25, l["f0"] + 1.6, f"x{i}", color=c, ha="left", fontsize=9, fontweight="bold")
        ax.set_title(f"r1 = r2 = {r}", fontsize=10)
        ax.set_xlabel("x")
        ax.set_ylim(-46, 10)
    axes[0].set_ylabel("f(x) = −x² + 4x")
    axes[0].text(2.15, -40, "maximum x = 2", color=ROUGE, fontsize=8)
    fig.suptitle("Exercice 3 — première itération (cercle vide : t = 0, plein : t = 1)", fontweight="bold")
    sauver(fig, "ex3_iteration1.png")


def figure_essaim(log):
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.9), sharey=True)
    for ax, (w, titre) in zip(axes, ((0.8, "paramètres du TD : inertie 0,8"),
                                     (0.4, "même chose avec une inertie de 0,4"))):
        ancien = EX3.C1
        EX3.C1 = w
        _, _, _, pos = EX3.pso(n=10, iterations=40, seed=0, trajectoires=True)
        ecarts = []
        for s in range(NB_GRAINES):
            _, _, _, p = EX3.pso(n=10, iterations=40, seed=s, trajectoires=True)
            ecarts.append(statistics.pstdev(p[-1]))
        EX3.C1 = ancien
        pos = np.array(pos)
        for k in range(pos.shape[1]):
            ax.plot(pos[:, k], lw=0.9, alpha=0.75)
        ax.axhline(2, color=ROUGE, lw=1, ls=":")
        ax.set_title(f"{titre}\nécart-type final moyen ({NB_GRAINES} graines) : {statistics.mean(ecarts):.3f}",
                     fontsize=10)
        ax.set_xlabel("itération")
        log.append(f"essaim inertie {w}: écart-type des positions à t=40 = {statistics.mean(ecarts):.4f}")
    axes[0].set_ylabel("position des 10 particules")
    fig.suptitle("Exercice 3 — trajectoires de l'essaim (c2 = c3 = 2)", fontweight="bold")
    sauver(fig, "ex3_essaim.png")


# ================================================================ sac à dos
def figure_comparaison(log):
    inst = INSTANCE_50
    opt, _ = programmation_dynamique(inst)
    g, _ = glouton(inst)
    n = len(inst["poids"])
    pso_h, aco_h, pso_f, aco_f = [], [], [], []
    for s in range(NB_GRAINES):
        _, v, h = PSO.pso(inst, seed=s)
        pso_h.append(h)
        pso_f.append(v)
        _, v, h = ACO.colonie_de_fourmis(inst, seed=s)
        aco_h.append(h)
        aco_f.append(v)
    # abscisse = nombre de sacs évalués, pour une comparaison équitable
    x_pso = [30 * (k + 1) for k in range(len(pso_h[0]))]
    x_aco = [n * (k + 1) for k in range(len(aco_h[0]))]
    fig, ax = plt.subplots(figsize=(8, 4))
    for xs, hs, c, nom in ((x_pso, pso_h, BLEU, "PSO binaire"), (x_aco, aco_h, VERT, "colonie de fourmis")):
        arr = np.array(hs, dtype=float)
        ax.plot(xs, arr.mean(axis=0), color=c, lw=2, label=f"{nom} (moyenne)")
        ax.fill_between(xs, arr.min(axis=0), arr.max(axis=0), color=c, alpha=0.15)
    ax.axhline(opt, color=ROUGE, ls=":", lw=1)
    ax.text(5000, opt + 2, f"optimum exact {opt}", color=ROUGE, ha="right", fontsize=8)
    ax.axhline(g, color=GRIS, ls="--", lw=1)
    ax.text(5000, g + 2, f"glouton {g}", color=GRIS, ha="right", fontsize=8)
    ax.set_xlabel("nombre de sacs évalués")
    ax.set_ylabel("meilleure valeur trouvée")
    ax.set_ylim(g - 40, opt + 12)
    ax.legend(fontsize=8, loc="lower right", frameon=False)
    ax.set_title(f"Sac à dos, instance corrélée de {n} objets ({NB_GRAINES} graines, zone = min/max)",
                 fontweight="bold", fontsize=10)
    sauver(fig, "sac_pso_vs_aco.png")
    for nom, f in (("PSO", pso_f), ("ACO", aco_f)):
        log.append(f"{nom}: moyenne {statistics.mean(f):.2f}  min {min(f)}  max {max(f)}  "
                   f"optimum atteint {sum(v == opt for v in f)}/{NB_GRAINES}")
    log.append(f"optimum {opt}, glouton {g}")


def figure_pheromones():
    inst = INSTANCE_50
    _, x_opt = programmation_dynamique(inst)
    _, _, _, traces = ACO.colonie_de_fourmis(inst, seed=1, suivre_pheromones=True)
    ordre = sorted(range(len(x_opt)), key=lambda j: (-x_opt[j], inst["poids"][j]))
    mat = np.array(traces)[:, ordre].T
    fig, ax = plt.subplots(figsize=(9, 5))
    im = ax.imshow(mat, aspect="auto", cmap="magma", interpolation="nearest")
    nb_opt = sum(x_opt)
    ax.axhline(nb_opt - 0.5, color="white", lw=1.2)
    ax.text(101, nb_opt / 2, f"{nb_opt} objets\nde l'optimum", va="center", fontsize=8)
    ax.text(101, nb_opt + (len(ordre) - nb_opt) / 2, "autres\nobjets", va="center", fontsize=8)
    ax.set_yticks([])
    ax.set_xlabel("itération")
    ax.set_ylabel("objets (triés par poids dans chaque groupe)")
    fig.colorbar(im, ax=ax, label="phéromone τ_j", pad=0.12)
    ax.set_title("Mémoire de la colonie : les phéromones se concentrent sur les objets de l'optimum",
                 fontweight="bold", fontsize=10)
    sauver(fig, "sac_pheromones.png")


def figure_beta(log):
    inst = INSTANCE_50
    opt, _ = programmation_dynamique(inst)
    betas = [0, 1, 2, 3, 5]
    moy, reussite = [], []
    for b in betas:
        vals = [ACO.colonie_de_fourmis(inst, beta=b, seed=s)[1] for s in range(NB_GRAINES)]
        moy.append(statistics.mean(vals))
        reussite.append(sum(v == opt for v in vals) / NB_GRAINES)
        log.append(f"ACO beta={b}: moyenne {moy[-1]:.2f}, optimum {reussite[-1]:.0%}")
    fig, a1 = plt.subplots(figsize=(7, 3.8))
    bars = a1.bar([str(b) for b in betas], reussite, color=VERT, alpha=0.8)
    for rect, r, m in zip(bars, reussite, moy):
        a1.text(rect.get_x() + rect.get_width() / 2, r + 0.02, f"{r:.0%}\n(moy. {m:.1f})",
                ha="center", fontsize=8)
    a1.set_ylim(0, 1.2)
    a1.set_xlabel("β (poids de la visibilité V/p)")
    a1.set_ylabel("taux d'optimum atteint")
    a1.set_title(f"Colonie de fourmis : influence de β ({NB_GRAINES} graines, α = 1)", fontweight="bold",
                 fontsize=10)
    sauver(fig, "sac_aco_beta.png")


def main():
    print("Sorties texte...")
    for nom, fn in (("sortie_exercice1.txt", EX1.main), ("sortie_exercice3.txt", EX3.main),
                    ("sortie_pso_sac_a_dos.txt", PSO.main), ("sortie_aco_sac_a_dos.txt", ACO.main)):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            fn()
        with open(os.path.join(OUT, nom), "w", encoding="utf-8") as fh:
            fh.write(buf.getvalue())
        print("  sortie :", nom)
    print("Figures...")
    log = []
    figure_schemas(log)
    figure_iteration_un()
    figure_essaim(log)
    figure_comparaison(log)
    figure_pheromones()
    figure_beta(log)
    with open(os.path.join(OUT, "sortie_experiences.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(log) + "\n")
    print("  sortie : sortie_experiences.txt")


if __name__ == "__main__":
    main()
