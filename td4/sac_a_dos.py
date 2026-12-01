"""Problème du sac à dos 0/1 : données, évaluation, réparation et solution exacte.

    maximiser   somme V_i x_i
    sous        somme p_i x_i <= C,   x_i dans {0, 1}

Ce module est partagé par le PSO (pso_sac_a_dos.py) et par la colonie de
fourmis (aco_sac_a_dos.py), pour qu'ils travaillent exactement sur le même
problème et qu'on puisse les comparer honnêtement.
"""
import random

# --------------------------------------------------------------- instances
# Petite instance classique (« P01 », 10 objets) : optimum connu = 309.
P01 = {
    "nom": "P01 (10 objets)",
    "valeurs": [92, 57, 49, 68, 60, 43, 67, 84, 87, 72],
    "poids": [23, 31, 29, 44, 53, 38, 63, 85, 89, 82],
    "capacite": 165,
}


def instance_correlee(n=50, seed=2028):
    """Instance « fortement corrélée » (classique dans la littérature) :
    v_i = p_i + 10. Le rapport valeur/poids favorise toujours les petits
    objets, ce qui piège la méthode gloutonne : sur cette instance elle
    reste à 1528 alors que l'optimum vaut 1592."""
    rng = random.Random(seed)
    poids = [rng.randint(1, 100) for _ in range(n)]
    valeurs = [p + 10 for p in poids]
    return {"nom": f"corrélée ({n} objets)", "valeurs": valeurs, "poids": poids,
            "capacite": sum(poids) // 2}


INSTANCE_50 = instance_correlee()


# --------------------------------------------------------------- évaluation
def poids_total(x, inst):
    return sum(p for p, b in zip(inst["poids"], x) if b)


def valeur_totale(x, inst):
    return sum(v for v, b in zip(inst["valeurs"], x) if b)


def est_realisable(x, inst):
    return poids_total(x, inst) <= inst["capacite"]


def reparer(x, inst):
    """Si le sac déborde, on retire d'abord les objets au plus mauvais
    rapport valeur/poids jusqu'à ce qu'il rentre. On ne rajoute rien :
    la réparation corrige, elle n'optimise pas à la place de l'algorithme."""
    x = list(x)
    charge = poids_total(x, inst)
    if charge <= inst["capacite"]:
        return x
    dedans = sorted((i for i, b in enumerate(x) if b),
                    key=lambda i: inst["valeurs"][i] / inst["poids"][i])
    for i in dedans:
        if charge <= inst["capacite"]:
            break
        x[i] = 0
        charge -= inst["poids"][i]
    return x


def objets(x):
    """Numéros (à partir de 1) des objets mis dans le sac."""
    return [i + 1 for i, b in enumerate(x) if b]


# --------------------------------------------------------------- référence
def programmation_dynamique(inst):
    """Solution exacte en O(n * C). Sert uniquement à vérifier les
    métaheuristiques : on sait ainsi si elles trouvent vraiment l'optimum."""
    V, P, C = inst["valeurs"], inst["poids"], inst["capacite"]
    n = len(V)
    T = [[0] * (C + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for c in range(C + 1):
            T[i][c] = T[i - 1][c]
            if P[i - 1] <= c:
                T[i][c] = max(T[i][c], T[i - 1][c - P[i - 1]] + V[i - 1])
    x, c = [0] * n, C
    for i in range(n, 0, -1):
        if T[i][c] != T[i - 1][c]:
            x[i - 1] = 1
            c -= P[i - 1]
    return T[n][C], x


def glouton(inst):
    """Remplir par rapport valeur/poids décroissant (pour comparaison)."""
    ordre = sorted(range(len(inst["poids"])),
                   key=lambda i: inst["valeurs"][i] / inst["poids"][i], reverse=True)
    x, charge = [0] * len(ordre), 0
    for i in ordre:
        if charge + inst["poids"][i] <= inst["capacite"]:
            x[i] = 1
            charge += inst["poids"][i]
    return valeur_totale(x, inst), x
