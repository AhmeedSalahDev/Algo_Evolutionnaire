"""Sac à dos 0/1 par colonie de fourmis (ACO).

Ce code est construit en miroir du programme TSP vu en cours : on retrouve
les mêmes fonctions (tour_de_fourmi, calculer_probabilites, choix de l'étape
suivante, mettre_a_jour_pheromones, colonie_de_fourmis) et les mêmes
paramètres (alpha, beta, évaporation, dépôt). Ce qui change :

  TSP                                   Sac à dos
  ------------------------------------  ------------------------------------------
  une fourmi visite des VILLES          une fourmi remplit un sac avec des OBJETS
  candidates = villes non visitées      candidates = objets non pris QUI RENTRENT
  le tour s'arrête quand tout est vu    le tour s'arrête quand plus rien ne rentre
  visibilité eta_ij = 1 / d_ij          visibilité eta_j = 1 / d_j = V_j / p_j
  phéromones sur les ARÊTES (i, j)      phéromones sur les OBJETS j : dans un sac,
                                        l'ordre de remplissage ne compte pas
  on MINIMISE la longueur L             on MAXIMISE la valeur V(S)
  dépôt Q / L                           dépôt Q * V(S) / somme de toutes les valeurs

On corrige aussi le bug du programme TSP : quand toutes les probabilités
valent 0 (distance infinie), la division 0/0 donnait « nan » et la fonction
de choix renvoyait None, ce qui faisait planter le programme.

Lancer depuis la racine du dépôt :  python -m td4.aco_sac_a_dos
"""
import random

from td4.sac_a_dos import (INSTANCE_50, P01, objets, poids_total,
                           programmation_dynamique, valeur_totale)


def distance(j, inst):
    """« Distance » vers l'objet j : le poids payé par unité de valeur gagnée.
    Plus elle est petite, plus l'objet est intéressant (comme une ville proche)."""
    return inst["poids"][j] / inst["valeurs"][j]


def calculer_probabilites(candidats, pheromones, inst, alpha, beta):
    """p_j = tau_j^alpha * eta_j^beta / somme(...) pour les objets candidats."""
    poids = [(j, (pheromones[j] ** alpha) * ((1 / distance(j, inst)) ** beta)) for j in candidats]
    total = sum(p for _, p in poids)
    if total == 0:                                    # garde-fou absent du code TSP
        return [(j, 1 / len(candidats)) for j in candidats]
    return [(j, p / total) for j, p in poids]


def choisir_prochain_objet(probabilites, rng):
    rand = rng.random()
    cumul = 0.0
    for j, p in probabilites:
        cumul += p
        if rand <= cumul:
            return j
    return probabilites[-1][0]                       # sécurité contre les arrondis


def tour_de_fourmi(inst, pheromones, alpha, beta, rng):
    """Une fourmi part d'un sac vide et ajoute des objets un par un, tant
    qu'il en reste qui rentrent. Comme dans le TSP où la ville de départ est
    tirée au hasard, le premier objet est choisi uniformément."""
    n, C = len(inst["poids"]), inst["capacite"]
    sac = [0] * n
    charge = 0
    premier = True
    while True:
        candidats = [j for j in range(n) if not sac[j] and charge + inst["poids"][j] <= C]
        if not candidats:
            break
        if premier:
            j = rng.choice(candidats)
            premier = False
        else:
            j = choisir_prochain_objet(calculer_probabilites(candidats, pheromones, inst, alpha, beta), rng)
        sac[j] = 1
        charge += inst["poids"][j]
    return sac


def mettre_a_jour_pheromones(pheromones, sacs, inst, taux_evaporation, depot_pheromones,
                             meilleur_sac=None, tau_min=0.01):
    """Évaporation puis dépôt. Une fourmi dépose sur chaque objet de son sac,
    d'autant plus que son sac vaut cher. Le meilleur sac connu dépose une
    deuxième fois (renforcement élitiste). tau_min évite qu'un objet devienne
    définitivement impossible à choisir."""
    somme_valeurs = sum(inst["valeurs"])
    for j in range(len(pheromones)):
        pheromones[j] *= (1 - taux_evaporation)
    deposants = list(sacs) + ([meilleur_sac] if meilleur_sac is not None else [])
    for sac in deposants:
        q = depot_pheromones * valeur_totale(sac, inst) / somme_valeurs
        for j, b in enumerate(sac):
            if b:
                pheromones[j] += q
    for j in range(len(pheromones)):
        pheromones[j] = max(pheromones[j], tau_min)


def colonie_de_fourmis(inst, nb_fourmis=None, nb_iterations=100, alpha=1.0, beta=2.0,
                       taux_evaporation=0.1, depot_pheromones=1.0, seed=None, suivre_pheromones=False):
    """Boucle principale. Par défaut : autant de fourmis que d'objets."""
    rng = random.Random(seed)
    n = len(inst["poids"])
    nb_fourmis = nb_fourmis or n
    pheromones = [0.1] * n                           # même initialisation que le code TSP
    meilleur_sac, meilleure_valeur = None, -1
    historique, traces = [], []

    for _ in range(nb_iterations):
        sacs = [tour_de_fourmi(inst, pheromones, alpha, beta, rng) for _ in range(nb_fourmis)]
        meilleur_iteration = max(sacs, key=lambda s: valeur_totale(s, inst))
        v = valeur_totale(meilleur_iteration, inst)
        if v > meilleure_valeur:
            meilleur_sac, meilleure_valeur = meilleur_iteration, v
        mettre_a_jour_pheromones(pheromones, sacs, inst, taux_evaporation, depot_pheromones, meilleur_sac)
        historique.append(meilleure_valeur)
        if suivre_pheromones:
            traces.append(list(pheromones))

    if suivre_pheromones:
        return meilleur_sac, meilleure_valeur, historique, traces
    return meilleur_sac, meilleure_valeur, historique


def main():
    for inst in (P01, INSTANCE_50):
        opt, _ = programmation_dynamique(inst)
        sac, val, hist = colonie_de_fourmis(inst, seed=1)
        print(f"Instance {inst['nom']}, capacité {inst['capacite']}")
        if len(sac) <= 10:
            print(f"  Meilleur sac trouvé : objets {objets(sac)}")
        print(f"  Valeur = {val}  (poids {poids_total(sac, inst)} / {inst['capacite']})"
              f"   optimum exact = {opt}   écart = {100 * (opt - val) / opt:.2f} %")
        atteint = next(k for k, v in enumerate(hist) if v == val)
        print(f"  meilleure valeur atteinte à l'itération {atteint + 1}\n")


if __name__ == "__main__":
    main()
