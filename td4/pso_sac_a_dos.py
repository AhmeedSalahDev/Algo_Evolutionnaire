"""Sac à dos 0/1 par essaim de particules (PSO binaire).

Ce code reprend la structure du PSO fourni en cours (Rastrigin) : mêmes noms
de fonctions et de paramètres, mêmes équations de vitesse. Trois choses changent
parce que le sac à dos est un problème BINAIRE de MAXIMISATION :

1. Position binaire (PSO binaire de Kennedy & Eberhart, 1997) : la vitesse
   reste réelle, mais elle devient une PROBABILITÉ de mettre le bit à 1 :
       x_ij = 1  si  rand < sigmoid(v_ij),  sinon 0.
   Une vitesse très positive -> l'objet est presque sûrement pris.
2. Contrainte de capacité : une particule qui déborde est réparée
   (on retire les objets au plus mauvais rapport valeur/poids).
3. On maximise : argmax au lieu de argmin, « > » au lieu de « < ».

Et on corrige les bugs du code fourni (voir README) :
- personal_best_values n'était jamais mis à jour -> gbest restait bloqué
  sur la même particule pendant toute l'exécution ;
- l'inertie AUGMENTAIT de 0,4 à 0,9 ; on la fait DÉCROÎTRE (exploration
  au début, exploitation à la fin), comme dans la version classique ;
- les coefficients étaient tirés au hasard entre 0 et 3 à chaque exécution ;
  on les fixe à 2 pour avoir des résultats comparables.

Lancer depuis la racine du dépôt :  python -m td4.pso_sac_a_dos
"""
import numpy as np

from td4.sac_a_dos import (INSTANCE_50, P01, objets, poids_total,
                           programmation_dynamique, reparer)


def objective_function(x, inst):
    """Valeur du sac (x doit déjà être réalisable)."""
    return float(np.dot(x, inst["valeurs"]))


def sigmoid(v):
    return 1.0 / (1.0 + np.exp(-v))


def position_depuis_vitesse(v, inst, rng):
    """Tire une position binaire à partir des vitesses, puis la répare."""
    x = (rng.random(v.shape) < sigmoid(v)).astype(int)
    return np.array(reparer(x, inst))


def pso(inst, num_particles=30, num_iterations=150, inertia_weight_min=0.4, inertia_weight_max=0.9,
        cognitive_coeff=2.0, social_coeff=2.0, velocity_min=-4.0, velocity_max=4.0, seed=None):
    """PSO binaire. Renvoie (meilleure solution, sa valeur, historique du gbest)."""
    rng = np.random.default_rng(seed)
    n = len(inst["valeurs"])

    # Initialisation : vitesses aléatoires, positions tirées à partir des vitesses
    particles_velocity = rng.uniform(velocity_min, velocity_max, size=(num_particles, n))
    particles_position = np.array([position_depuis_vitesse(v, inst, rng) for v in particles_velocity])

    personal_best_positions = particles_position.copy()
    personal_best_values = np.array([objective_function(p, inst) for p in particles_position])

    global_best_index = np.argmax(personal_best_values)
    global_best_position = personal_best_positions[global_best_index].copy()
    global_best_value = personal_best_values[global_best_index]
    historique = [global_best_value]

    for iteration in range(num_iterations):
        # Inertie décroissante : 0,9 au début -> 0,4 à la fin
        inertia_weight = inertia_weight_max - (inertia_weight_max - inertia_weight_min) * (iteration / num_iterations)

        for i in range(num_particles):
            # r1, r2 tirés par composante (un par objet)
            r1, r2 = rng.random(n), rng.random(n)
            new_velocity = (inertia_weight * particles_velocity[i]
                            + cognitive_coeff * r1 * (personal_best_positions[i] - particles_position[i])
                            + social_coeff * r2 * (global_best_position - particles_position[i]))
            particles_velocity[i] = np.clip(new_velocity, velocity_min, velocity_max)
            particles_position[i] = position_depuis_vitesse(particles_velocity[i], inst, rng)

            current_value = objective_function(particles_position[i], inst)
            if current_value > personal_best_values[i]:            # <- la ligne qui manquait
                personal_best_values[i] = current_value
                personal_best_positions[i] = particles_position[i].copy()
                if current_value > global_best_value:
                    global_best_value = current_value
                    global_best_position = particles_position[i].copy()

        historique.append(global_best_value)

    return global_best_position, global_best_value, historique


def main():
    for inst in (P01, INSTANCE_50):
        opt, _ = programmation_dynamique(inst)
        best, val, hist = pso(inst, seed=1)
        print(f"Instance {inst['nom']}, capacité {inst['capacite']}")
        if len(best) <= 10:
            print(f"  Meilleur sac trouvé : objets {objets(best)}")
        print(f"  Valeur = {val:.0f}  (poids {poids_total(best, inst)} / {inst['capacite']})"
              f"   optimum exact = {opt}   écart = {100 * (opt - val) / opt:.2f} %")
        atteint = next(k for k, v in enumerate(hist) if v == val)
        print(f"  meilleure valeur atteinte à l'itération {atteint}\n")


if __name__ == "__main__":
    main()
