"""TD4 — Exercice 1 : théorème des schémas (Holland).

    m(H, t+1) >= m(H, t) * f(H) / f_moy * [1 - pc * delta(H) / (l - 1) - o(H) * pm]

On calcule la borne, puis on la confronte à une simulation Monte-Carlo
d'une vraie génération (roulette + croisement en un point + mutation bit à bit),
pour voir à quel point la borne est « serrée ».

Lancer depuis la racine du dépôt :  python -m td4.exercice1_schemas
"""
import numpy as np

POPULATION = ["10001", "11100", "00011", "01110"]
ADAPTATIONS = [20, 10, 5, 15]
PM, PC = 0.01, 0.1
SCHEMAS = {"H1": "1****", "H2": "0**10"}


def est_instance(chaine, schema):
    return all(s == "*" or s == c for c, s in zip(chaine, schema))


def ordre(schema):
    """o(H) : nombre de positions fixées."""
    return sum(s != "*" for s in schema)


def longueur_utile(schema):
    """delta(H) : distance entre la première et la dernière position fixée."""
    fixes = [i for i, s in enumerate(schema) if s != "*"]
    return fixes[-1] - fixes[0] if fixes else 0


def borne_schema(schema, population=POPULATION, adaptations=ADAPTATIONS, pc=PC, pm=PM):
    """Renvoie un dictionnaire avec toutes les étapes du calcul."""
    l = len(schema)
    instances = [(c, f) for c, f in zip(population, adaptations) if est_instance(c, schema)]
    m = len(instances)
    f_moy = sum(adaptations) / len(adaptations)
    f_h = sum(f for _, f in instances) / m if m else 0.0
    o, d = ordre(schema), longueur_utile(schema)
    selection = m * f_h / f_moy
    survie_croisement = 1 - pc * d / (l - 1)
    facteur = 1 - pc * d / (l - 1) - o * pm               # forme du cours (approchée)
    facteur_exact = survie_croisement * (1 - pm) ** o      # sans approximer (1-pm)^o
    return {"schema": schema, "instances": instances, "m": m, "f_moy": f_moy, "f_H": f_h,
            "o": o, "delta": d, "l": l, "apres_selection": selection,
            "facteur": facteur, "borne": selection * facteur,
            "borne_exacte": selection * facteur_exact}


# ------------------------------------------------------------------ simulation
def simuler(nb_essais=200_000, pc=PC, pm=PM, seed=0):
    """Simule nb_essais fois le passage génération 0 -> génération 1 et
    renvoie, pour chaque schéma, le nombre moyen d'instances obtenues."""
    rng = np.random.default_rng(seed)
    pop = np.array([[int(b) for b in c] for c in POPULATION])
    n, l = pop.shape
    p = np.array(ADAPTATIONS) / sum(ADAPTATIONS)

    # sélection : n tirages à la roulette par essai
    parents = pop[rng.choice(n, size=(nb_essais, n), p=p)]          # (essais, n, l)
    # croisement en un point, couples (0,1) et (2,3)
    enfants = parents.copy()
    for a, b in ((0, 1), (2, 3)):
        croise = rng.random(nb_essais) < pc
        point = rng.integers(1, l, size=nb_essais)                    # coupure après le bit point
        queue = np.arange(l)[None, :] >= point[:, None]
        echange = croise[:, None] & queue
        enfants[:, a] = np.where(echange, parents[:, b], parents[:, a])
        enfants[:, b] = np.where(echange, parents[:, a], parents[:, b])
    # mutation bit à bit
    enfants ^= (rng.random(enfants.shape) < pm).astype(enfants.dtype)

    res = {}
    for nom, schema in SCHEMAS.items():
        masque = np.array([s != "*" for s in schema])
        valeurs = np.array([int(s) if s != "*" else 0 for s in schema])
        ok = np.all((enfants == valeurs) | ~masque, axis=2)
        res[nom] = ok.sum(axis=1).mean()
    return res


def main():
    f_moy = sum(ADAPTATIONS) / len(ADAPTATIONS)
    print(f"Population : {POPULATION}, adaptations {ADAPTATIONS}")
    print(f"f moyenne = {sum(ADAPTATIONS)} / 4 = {f_moy}   pc = {PC}, pm = {PM}, l = 5\n")
    for nom, schema in SCHEMAS.items():
        r = borne_schema(schema)
        print(f"{nom} = {schema}")
        print(f"  instances : {r['instances']}  ->  m(H,0) = {r['m']}")
        print(f"  f(H) = {r['f_H']}   o(H) = {r['o']}   delta(H) = {r['delta']}")
        print(f"  après sélection : {r['m']} x {r['f_H']} / {r['f_moy']} = {r['apres_selection']:.4f}")
        print(f"  facteur de survie : 1 - {PC}x{r['delta']}/{r['l'] - 1} - {r['o']}x{PM} = {r['facteur']:.4f}")
        print(f"  m({nom}, 1) >= {r['borne']:.4f}   (sans approximer (1-pm)^o : {r['borne_exacte']:.4f})\n")
    sim = simuler()
    print("Simulation Monte-Carlo (200 000 générations) :")
    for nom in SCHEMAS:
        print(f"  {nom} : nombre moyen d'instances en génération 1 = {sim[nom]:.4f}")


if __name__ == "__main__":
    main()
