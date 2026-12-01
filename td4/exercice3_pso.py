"""TD4 — Exercice 3 : PSO pour maximiser f(x) = -x² + 4x sur [-5, 5].

Notations de l'énoncé : c1 = 0.8 est l'inertie, c2 = c3 = 2 les accélérations.

    v(t+1) = c1 * v(t) + c2 * r1 * (pbest - x(t)) + c3 * r2 * (gbest - x(t))
    x(t+1) = x(t) + v(t+1)

Lancer depuis la racine du dépôt :  python -m td4.exercice3_pso
"""
import random

X_MIN, X_MAX = -5.0, 5.0
C1, C2, C3 = 0.8, 2.0, 2.0       # inertie, accélération cognitive, accélération sociale


def f(x):
    return -x * x + 4 * x


# ------------------------------------------------------------ question 1
def iteration_un(x0, r1, r2, v0=None):
    """Applique UNE itération sur les particules de l'énoncé, avec des r fixés
    (pour pouvoir comparer avec le calcul à la main). Renvoie un tableau de
    dictionnaires, un par particule, plus le gbest avant/après."""
    v0 = v0 or [0.0] * len(x0)
    pbest = list(x0)                                  # 1-a) à t = 0, pbest_i = x_i
    gbest = max(pbest, key=f)                         # 1-b)
    lignes = []
    for x, v, pb in zip(x0, v0, pbest):
        v1 = C1 * v + C2 * r1 * (pb - x) + C3 * r2 * (gbest - x)
        x1 = min(max(x + v1, X_MIN), X_MAX)
        pb1 = x1 if f(x1) > f(pb) else pb             # amélioration stricte
        lignes.append({"x0": x, "f0": f(x), "v1": v1, "x1": x1, "f1": f(x1), "pbest1": pb1})
    gbest1 = max([l["pbest1"] for l in lignes] + [gbest], key=f)
    return gbest, lignes, gbest1


# ------------------------------------------------------------ question 2
def initialisation(n, rng, v_max=1.0):
    """2-a) n particules aléatoires dans [-5, 5], vitesses aléatoires dans
    [-v_max, v_max]. Une boucle sur n avec un travail constant -> O(n)."""
    x = [rng.uniform(X_MIN, X_MAX) for _ in range(n)]
    v = [rng.uniform(-v_max, v_max) for _ in range(n)]
    pbest = list(x)
    f_pbest = [f(xi) for xi in x]
    g = max(range(n), key=lambda i: f_pbest[i])
    return x, v, pbest, f_pbest, pbest[g], f_pbest[g]


def pso(n=10, iterations=30, v_max=2.0, seed=None, trajectoires=False):
    """2-c) PSO complet. Coût : O(n) pour l'initialisation, O(n) par
    itération, donc O(n * T) au total (une évaluation de f est O(1))."""
    rng = random.Random(seed)
    x, v, pbest, f_pbest, gbest, f_gbest = initialisation(n, rng, v_max)
    historique = [f_gbest]
    positions = [list(x)]
    for _ in range(iterations):
        for i in range(n):
            r1, r2 = rng.random(), rng.random()
            v[i] = C1 * v[i] + C2 * r1 * (pbest[i] - x[i]) + C3 * r2 * (gbest - x[i])
            v[i] = max(-v_max, min(v_max, v[i]))          # limitation de la vitesse
            x[i] = max(X_MIN, min(X_MAX, x[i] + v[i]))    # rester dans [-5, 5]
            fx = f(x[i])
            if fx > f_pbest[i]:
                pbest[i], f_pbest[i] = x[i], fx
                if fx > f_gbest:
                    gbest, f_gbest = x[i], fx
        historique.append(f_gbest)
        positions.append(list(x))
    if trajectoires:
        return gbest, f_gbest, historique, positions
    return gbest, f_gbest, historique


def afficher_iteration(titre, r1, r2):
    gbest, lignes, gbest1 = iteration_un([2.0, 4.0, -1.0], r1, r2)
    print(f"\n{titre}  (r1 = {r1}, r2 = {r2})")
    print(f"  {'i':>2} {'x0':>5} {'f(x0)':>6} {'v1':>6} {'x1':>6} {'f(x1)':>6} {'pbest1':>7}")
    for i, l in enumerate(lignes, 1):
        print(f"  {i:>2} {l['x0']:5.1f} {l['f0']:6.1f} {l['v1']:6.2f} {l['x1']:6.2f} {l['f1']:6.2f} {l['pbest1']:7.2f}")
    print(f"  gbest0 = {gbest}   gbest1 = {gbest1}")


def main():
    print("f(2) =", f(2), " f(4) =", f(4), " f(-1) =", f(-1))
    print("1-a) pbest = [2, 4, -1]   1-b) gbest = 2 (f = 4, c'est déjà le maximum de f)")
    afficher_iteration("1-c) cas r = 1 (borne haute des tirages)", 1.0, 1.0)
    afficher_iteration("1-c) cas r = 0.5 (valeur moyenne des tirages)", 0.5, 0.5)
    rng = random.Random(4)
    r1, r2 = round(rng.random(), 2), round(rng.random(), 2)
    afficher_iteration("1-c) cas d'un vrai tirage aléatoire", r1, r2)

    print("\n2) PSO complet, n = 10 particules, 30 itérations, 5 graines :")
    for s in range(5):
        g, fg, h = pso(seed=s)
        it = next(k for k, val in enumerate(h) if val >= 3.9999)
        print(f"   graine {s} : gbest = {g:.6f}  f = {fg:.8f}  (|gbest - 2| < 0,01 dès l'itération {it})")


if __name__ == "__main__":
    main()
