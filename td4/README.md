# TD4 – Schémas, essaims de particules et colonies de fourmis

Faculté des Sciences de Sfax — Algorithmes évolutionnaires.

Ce dossier contient ma correction des **exercices 1, 3 et 4** du TD4 (dans cet ordre, comme demandé),
puis deux programmes Python qui résolvent le **problème du sac à dos** :

- par **essaim de particules (PSO)**, en partant du code PSO vu en cours (fonction de Rastrigin) ;
- par **colonie de fourmis (ACO)**, en partant du code TSP vu en cours.

En lisant les deux codes fournis, j'ai trouvé un bug dans chacun. Je les explique plus bas, parce
que les comprendre aide vraiment à comprendre les algorithmes.

Tous les chiffres de ce compte rendu sortent du code (voir `sorties/`).

## Contenu

| Fichier | Rôle |
|---|---|
| `exercice1_schemas.py` | Théorème des schémas + simulation d'une vraie génération |
| `exercice3_pso.py` | Itération 1 à la main, initialisation et PSO complet pour f(x) = −x² + 4x |
| `sac_a_dos.py` | Instances, évaluation, réparation, solution exacte (programmation dynamique) |
| `pso_sac_a_dos.py` | Sac à dos par PSO binaire (inspiré du code PSO du cours) |
| `aco_sac_a_dos.py` | Sac à dos par colonie de fourmis (inspiré du code TSP du cours) |
| `experiences.py` | Toutes les figures et comparaisons |
| `figures/`, `sorties/` | Graphes et sorties console |

```bash
# depuis la racine du dépôt
pip install numpy matplotlib
python -m td4.exercice1_schemas
python -m td4.exercice3_pso
python -m td4.pso_sac_a_dos
python -m td4.aco_sac_a_dos
python -m td4.experiences          # régénère figures/ et sorties/ (~3 min)
```

---

## Exercice 1 — théorème des schémas

| N | Chaîne | Adaptation |
|---|---|---|
| 1 | 10001 | 20 |
| 2 | 11100 | 10 |
| 3 | 00011 | 5 |
| 4 | 01110 | 15 |

On utilise le théorème des schémas de Holland :

```
m(H, t+1) ≥ m(H, t) · f(H) / f̄ · [ 1 − pc · δ(H)/(l − 1) − o(H) · pm ]
```

- m(H, t) : nombre d'instances du schéma ; f(H) : adaptation moyenne de ces instances ;
- f̄ : adaptation moyenne de la population = (20 + 10 + 5 + 15)/4 = **12,5** ;
- o(H) : ordre (positions fixées) ; δ(H) : longueur utile (distance entre la première et la
  dernière position fixée) ; l = 5.

### a) H1 = 1****

- Instances : `10001` (20) et `11100` (10) → m(H1, 0) = 2, f(H1) = (20 + 10)/2 = 15.
- o(H1) = 1, δ(H1) = 0 (une seule position fixée).

```
m(H1, 1) ≥ 2 × 15/12,5 × [1 − 0,1 × 0/4 − 1 × 0,01]
         ≥ 2,4 × 0,99
         ≥ 2,376
```

Le croisement ne peut pas casser ce schéma (δ = 0) : seule la mutation du premier bit le menace.

### b) H2 = 0**10

- Instances : seulement `01110` (15). `00011` commence bien par 0, mais finit par `11` au lieu de
  `10`. Donc m(H2, 0) = 1, f(H2) = 15.
- o(H2) = 3, δ(H2) = 5 − 1 = 4 (positions 1 et 5).

```
m(H2, 1) ≥ 1 × 15/12,5 × [1 − 0,1 × 4/4 − 3 × 0,01]
         ≥ 1,2 × 0,87
         ≥ 1,044
```

Sans l'approximation (1 − pm)^o ≈ 1 − o·pm, on obtient 1,2 × 0,9 × 0,99³ ≈ 1,048. La différence
est négligeable avec pm = 0,01.

### Vérification par simulation

Le théorème donne une **borne inférieure**. Pour voir ce qu'elle vaut en pratique, j'ai simulé
200 000 fois le passage de la génération 0 à la génération 1 (roulette, croisement en un point avec
pc = 0,1, mutation bit à bit avec pm = 0,01) :

![Borne contre simulation](figures/ex1_schemas.png)

| | borne | simulation |
|---|---|---|
| H1 | 2,376 | 2,391 |
| H2 | 1,044 | 1,109 |

La borne est toujours respectée. Pour H1 elle est presque exacte : la petite différence vient des
chaînes qui commencent par 0 et dont le premier bit mute en 1, ce que la borne ignore. Pour H2
l'écart est plus grand, parce que le croisement peut aussi **créer** des instances de H2 et pas
seulement en détruire. Par exemple, `000|11` × `011|10` coupé après le 3e bit donne `00010`, qui
est une instance de H2. Le théorème ne compte que les pertes, d'où son côté pessimiste.

---

## Exercice 3 — PSO pour maximiser f(x) = −x² + 4x, x ∈ [−5, 5]

Avant de calculer quoi que ce soit : f'(x) = −2x + 4 = 0 donne x = 2, et f(2) = 4. Le maximum est
donc en **x = 2**, et la particule x1 = 2 est **déjà sur l'optimum** dès le départ.

Équations, avec les notations de l'énoncé (c1 = inertie, c2 et c3 = accélérations) :

```
v_i(t+1) = c1·v_i(t) + c2·r1·(pbest_i − x_i(t)) + c3·r2·(gbest − x_i(t))
x_i(t+1) = x_i(t) + v_i(t+1)
```

r1 et r2 sont tirés uniformément dans [0, 1].

### 1-a) pbest

À l'initialisation, chaque particule n'a vu qu'une position, donc **pbest_i = x_i** :

| particule | x | f(x) | pbest |
|---|---|---|---|
| 1 | 2 | 4 | 2 |
| 2 | 4 | 0 | 4 |
| 3 | −1 | −5 | −1 |

### 1-b) gbest

gbest = la meilleure des pbest = **2** (f = 4).

### 1-c) Première itération

Comme pbest_i = x_i, le terme cognitif c2·r1·(pbest_i − x_i) est **nul** : seule l'attraction vers
gbest compte. Et comme v = 0, l'inertie ne compte pas non plus :

```
v_i¹ = 2·r2·(2 − x_i)        x_i¹ = x_i + v_i¹
```

- Particule 1 : v1¹ = 2·r2·(2 − 2) = 0 → **x1¹ = 2**, elle ne bouge pas.
- Particule 2 : v2¹ = 2·r2·(2 − 4) = −4·r2 → x2¹ = 4 − 4·r2.
- Particule 3 : v3¹ = 2·r2·(2 + 1) = 6·r2 → x3¹ = −1 + 6·r2.

Le résultat dépend du tirage. Je donne trois cas :

| | r2 = 1 | r2 = 0,5 | tirage aléatoire (r1 = 0,24, r2 = 0,10) |
|---|---|---|---|
| v2¹ ; x2¹ ; f | −4 ; **0** ; 0 | −2 ; **2** ; 4 | −0,4 ; **3,6** ; 1,44 |
| v3¹ ; x3¹ ; f | 6 ; **5** ; −5 | 3 ; **2** ; 4 | 0,6 ; **−0,4** ; −1,76 |
| pbest1 ; pbest2 ; pbest3 | 2 ; 4 ; −1 | 2 ; 2 ; 2 | 2 ; 3,6 ; −0,4 |
| gbest¹ | 2 | 2 | 2 |

![Première itération](figures/ex3_iteration1.png)

Quelques remarques :

- **gbest¹ = 2 dans tous les cas** : aucune particule ne peut dépasser f = 4.
- Avec r = 1, les particules 2 et 3 **sautent par-dessus** l'optimum (4 → 0 et −1 → 5). Elles
  tombent sur des positions de même valeur (f(0) = f(4) et f(5) = f(−1)), donc pbest ne change pas,
  puisqu'on ne remplace pbest qu'en cas d'amélioration stricte.
- Avec r = 0,5, tout le monde arrive pile sur x = 2 en une itération.
- On peut montrer que pour **tout r2 strictement entre 0 et 1**, les particules 2 et 3 s'améliorent
  strictement : f(4 − 4r) > 0 ⇔ 0 < r < 1, et f(−1 + 6r) > −5 ⇔ 0 < r < 1.

### 2-a) Algorithme d'initialisation

```
Algorithme InitialisationPSO(n)
    pour i de 1 à n faire
        x[i] ← aléatoire uniforme dans [−5, 5]
        v[i] ← aléatoire uniforme dans [−vmax, vmax]
        pbest[i] ← x[i]
        fpbest[i] ← f(x[i])
    fin pour
    g ← 1
    pour i de 2 à n faire
        si fpbest[i] > fpbest[g] alors g ← i
    fin pour
    gbest ← pbest[g] ; fgbest ← fpbest[g]
    retourner x, v, pbest, fpbest, gbest, fgbest
Fin
```

### 2-b) Complexité

Chaque boucle fait n tours avec un travail constant (évaluer f coûte O(1) ici). L'initialisation
est donc en **O(n)** en temps, et aussi en O(n) en mémoire pour stocker x, v et pbest. Dans le cas
général, avec d dimensions et une évaluation de coût C_f, elle coûte O(n·(d + C_f)).

### 2-c) Algorithme PSO complet

```
Algorithme PSO(n, T)                       { c1 = 0,8 ; c2 = c3 = 2 }
    x, v, pbest, fpbest, gbest, fgbest ← InitialisationPSO(n)
    pour t de 1 à T faire
        pour i de 1 à n faire
            r1, r2 ← aléatoires dans [0, 1]
            v[i] ← c1·v[i] + c2·r1·(pbest[i] − x[i]) + c3·r2·(gbest − x[i])
            v[i] ← borner(v[i], −vmax, vmax)
            x[i] ← borner(x[i] + v[i], −5, 5)
            si f(x[i]) > fpbest[i] alors
                pbest[i] ← x[i] ; fpbest[i] ← f(x[i])
                si fpbest[i] > fgbest alors gbest ← x[i] ; fgbest ← fpbest[i]
            fin si
        fin pour
    fin pour
    retourner gbest, fgbest
Fin
```

Complexité totale : **O(n·T)**. Je mets à jour gbest au fil de l'eau, dès qu'une particule
s'améliore (version asynchrone). On peut aussi attendre la fin de chaque itération (version
synchrone) ; les deux sont correctes.

### Ce que montre le programme

Avec n = 10 particules, le PSO trouve x = 2 à 0,01 près en 7 à 12 itérations selon la graine.
Mais en traçant les trajectoires, j'ai remarqué que l'essaim ne se « pose » jamais vraiment avec
les paramètres du TD :

![Trajectoires](figures/ex3_essaim.png)

Avec une inertie de 0,8, les particules oscillent encore autour de 2 après 40 itérations
(écart-type moyen 0,44). Avec 0,4, elles sont toutes collées à l'optimum (écart-type 0,006).
Ce n'est pas un hasard : une analyse classique de la stabilité du PSO (Poli, 2009) montre que
l'essaim converge si c2 + c3 < 24(1 − w²)/(7 − 5w), où w est l'inertie. Avec w = 0,8, la borne
vaut 2,88 et on a c2 + c3 = 4 : l'essaim est **instable**. Avec w = 0,4, la borne vaut 4,03 : c'est
juste stable. gbest trouve quand même l'optimum, mais les particules continuent d'explorer, ce
qui est une bonne chose sur une fonction plus difficile et une perte de temps sur celle-ci.

---

## Exercice 4 — sac à dos par colonie de fourmis

On a n objets O_i, de valeur V_i et de poids p_i, et un sac de capacité C.

### 1) Représentation et nombre de solutions

Une solution est un **vecteur binaire** x = (x_1, …, x_n), avec x_i = 1 si l'objet i est dans le
sac et 0 sinon. Par exemple, pour n = 5, x = (1, 0, 1, 1, 0) signifie qu'on prend les objets 1, 3
et 4.

Chaque x_i a 2 valeurs, donc il y a **2ⁿ solutions candidates**. Certaines ne respectent pas la
capacité : le nombre de solutions réalisables est inférieur ou égal à 2ⁿ. Pour donner un ordre de
grandeur, n = 10 donne 1 024 candidats, et n = 50 en donne 2⁵⁰ ≈ 1,1 × 10¹⁵.

### 2) Formulation mathématique

```
Maximiser    Z = Σ_{i=1..n} V_i · x_i
sous         Σ_{i=1..n} p_i · x_i ≤ C
             x_i ∈ {0, 1},  i = 1..n
```

### 3) Combien de fourmis, et que fait chacune ?

**Nombre de fourmis.** Je prends **m = n** fourmis, une par objet. C'est l'équivalent du TSP, où
l'on met souvent une fourmi par ville. En pratique, m entre n/2 et n donne un bon compromis : plus
de fourmis, c'est plus d'exploration par itération, mais un coût plus élevé.

**Rôle de chaque fourmi.** Chaque fourmi **construit une solution complète, objet par objet** :

1. Elle part d'un sac vide. Le premier objet est tiré au hasard, comme la ville de départ dans le
   TSP, pour que les fourmis ne fassent pas toutes la même chose.
2. Elle calcule la liste des **candidats** : les objets pas encore pris **qui rentrent encore**
   dans la capacité restante.
3. Elle choisit un candidat j avec la probabilité

   ```
   P_j = τ_j^α · η_j^β / Σ_{k candidat} τ_k^α · η_k^β
   ```

   où τ_j est la phéromone sur l'objet j (l'expérience de la colonie) et η_j la visibilité
   (l'intérêt immédiat de l'objet, voir question 4).
4. Elle met l'objet dans le sac, retire son poids de la capacité restante et recommence en 2.
5. Elle s'arrête quand **plus aucun objet ne rentre**. Une fourmi ne produit donc jamais de
   solution irréalisable, ce qui évite d'avoir à réparer ou pénaliser.
6. À la fin, elle évalue son sac, Z = Σ V_i, et **dépose des phéromones** sur les objets qu'elle a
   choisis, d'autant plus que Z est grand.

**Différence importante avec le TSP.** Dans un tour, l'ordre des villes compte, c'est pourquoi les
phéromones sont sur les **arêtes** (i, j). Dans un sac, l'ordre de remplissage ne compte pas :
{1, 3} et {3, 1} sont le même sac. Je mets donc les phéromones **sur les objets** (un vecteur τ_j)
et non sur des paires d'objets.

### 4) Une distance entre objets

Dans le TSP, η_ij = 1/d_ij : on préfère les villes proches. Pour le sac à dos, je propose :

```
d(i, j) = p_j / V_j          donc          η_j = 1 / d(i, j) = V_j / p_j
```

C'est le **poids qu'on « paie » pour chaque unité de valeur** en ajoutant l'objet j. Un objet
léger et précieux est « proche » ; un objet lourd et peu utile est « loin ». Cette distance ne
dépend pas de i, puisque l'objet qu'on vient de mettre dans le sac ne change pas l'intérêt du
suivant. C'est cohérent avec les phéromones sur les objets.

J'avais d'abord pensé à tenir compte de la capacité restante C_r, avec η_j = V_j · C_r / p_j.
En fait c'est inutile : C_r est le même pour tous les candidats d'une étape, donc il disparaît
quand on normalise les probabilités. La capacité intervient déjà dans la liste des candidats.

### 5) Algorithme de colonie de fourmis

```
Algorithme ACO_SacADos(V[1..n], p[1..n], C, m, T, α, β, ρ, Q)
    pour j de 1 à n faire τ[j] ← τ0 ; η[j] ← V[j] / p[j]
    meilleur ← ∅ ; Zmeilleur ← 0
    pour t de 1 à T faire
        pour k de 1 à m faire                          { construction des solutions }
            S[k] ← ∅ ; Cr ← C
            j ← objet tiré au hasard parmi ceux tels que p[j] ≤ Cr
            tant que j existe faire
                S[k] ← S[k] ∪ {j} ; Cr ← Cr − p[j]
                Cand ← { i ∉ S[k] : p[i] ≤ Cr }
                si Cand = ∅ alors j n'existe plus
                sinon choisir j dans Cand avec P_j = τ[j]^α η[j]^β / Σ_{i∈Cand} τ[i]^α η[i]^β
            fin tant que
            Z[k] ← Σ_{i∈S[k]} V[i]
            si Z[k] > Zmeilleur alors meilleur ← S[k] ; Zmeilleur ← Z[k]
        fin pour
        pour j de 1 à n faire τ[j] ← (1 − ρ) · τ[j]          { évaporation }
        pour k de 1 à m faire                                  { dépôt }
            pour j ∈ S[k] faire τ[j] ← τ[j] + Q · Z[k] / ΣV
        fin pour
        pour j ∈ meilleur faire τ[j] ← τ[j] + Q · Zmeilleur / ΣV    { renfort élitiste }
    fin pour
    retourner meilleur, Zmeilleur
Fin
```

Complexité : chaque fourmi fait au plus n ajouts, et chacun demande O(n) pour mettre à jour les
candidats. Une itération coûte donc O(m · n²), et l'algorithme **O(T · m · n²)**.

---

## Programmes Python du sac à dos

### Deux instances pour tester

- **P01** : 10 objets, C = 165, petite instance classique. Optimum = **309** (objets 1, 2, 3, 4, 6).
- **Instance « fortement corrélée »** : 50 objets avec v_i = p_i + 10 et C = 1252. C'est un type
  d'instance connu pour être difficile. La méthode gloutonne (trier par V/p) s'y arrête à **1528**,
  alors que l'optimum vaut **1592**.

Les optimums sont calculés **exactement** par programmation dynamique (`programmation_dynamique`
dans `sac_a_dos.py`). Sans ça, on ne pourrait pas dire si un algorithme a vraiment trouvé le
meilleur sac.

### 1) PSO binaire, inspiré du code du cours

J'ai gardé la structure du code fourni : mêmes fonctions (`objective_function`, `pso`), mêmes
paramètres (`inertia_weight_min/max`, `cognitive_coeff`, `social_coeff`, bornes de vitesse) et
mêmes équations de vitesse. Ce qui change :

- **Position binaire.** Une position réelle n'a pas de sens pour « prendre ou non un objet ».
  J'utilise le PSO binaire de Kennedy et Eberhart (1997) : la vitesse reste réelle, mais elle
  devient une probabilité. x_ij = 1 si rand < sigmoïde(v_ij), sinon 0. Une vitesse de +4 donne
  98 % de chances de prendre l'objet, une vitesse de −4 en donne 2 %.
- **Capacité.** Si une particule déborde, on la **répare** en retirant les objets au plus mauvais
  rapport V/p jusqu'à ce que ça rentre.
- **Maximisation.** `argmax` au lieu de `argmin`, et `>` au lieu de `<`.

**Les bugs du code PSO fourni.** En le relisant, j'ai trouvé trois problèmes :

1. `personal_best_values` est calculé une fois au début et **n'est jamais mis à jour**. Du coup,
   `np.argmin(personal_best_values)` renvoie toujours le même indice, et gbest suit toujours la
   même particule au lieu de la meilleure. Je l'ai mesuré en lançant le code fourni (c1 = c2 = 2,
   graines 0 à 19) : la valeur renvoyée vaut 43,7 en moyenne, alors que la meilleure particule de
   l'essaim était à 11,6. Le programme trouve donc de bonnes solutions, mais il ne les renvoie pas.
2. L'inertie **augmente** de 0,4 à 0,9 au fil des itérations. C'est l'inverse de l'usage : on veut
   beaucoup d'inertie au début pour explorer, et peu à la fin pour affiner. Ma version la fait
   décroître de 0,9 à 0,4.
3. `cognitive_coeff` et `social_coeff` sont tirés au hasard entre 0 et 3 à chaque exécution, donc
   deux exécutions ne sont pas comparables. Je les fixe à 2.

### 2) Colonie de fourmis, inspirée du code TSP du cours

Même architecture que le code TSP : `tour_de_fourmi`, `calculer_probabilites`,
`choisir_prochain_objet`, `mettre_a_jour_pheromones` et `colonie_de_fourmis`, avec les mêmes
paramètres (α = 1, β = 2, évaporation, dépôt, τ0 = 0,1). Le passage du TSP au sac à dos suit les
réponses de l'exercice 4 :

| TSP (code du cours) | Sac à dos (mon code) |
|---|---|
| la fourmi visite des villes | la fourmi remplit un sac |
| candidates = villes non visitées | candidats = objets non pris qui rentrent |
| fin quand toutes les villes sont vues | fin quand plus rien ne rentre |
| η_ij = 1/d_ij | η_j = V_j/p_j |
| phéromones sur les arêtes (matrice) | phéromones sur les objets (vecteur) |
| on minimise L, dépôt Q/L | on maximise Z, dépôt Q·Z/ΣV |

J'ai ajouté deux choses classiques. D'abord un **renfort élitiste** : le meilleur sac connu dépose
une deuxième fois. Ensuite un **plancher τ_min = 0,01**, pour qu'un objet ne devienne jamais
impossible à choisir. Le taux d'évaporation est de 0,1 (au lieu de 0,5 dans le code TSP), pour que
la colonie garde sa mémoire plus longtemps.

**Le bug du code TSP fourni.** Le programme plante avec
`TypeError: list indices must be integers or slices, not NoneType`. En le traçant, j'ai trouvé la
cause : la distance entre les villes 6 et 9 vaut `float('inf')`. Quand la fourmi est en 6 et que la
ville 9 est la seule restante, sa probabilité vaut 0, la normalisation fait 0/0 = `nan`, la
comparaison `rand <= nan` est toujours fausse, et `choisir_prochaine_ville` renvoie `None`. Même
quand il ne plante pas, environ 4 % des tours ont une longueur infinie, parce que l'arête de
retour vers la ville de départ peut valoir `inf`. On remarque aussi que la matrice n'est pas
symétrique (d[0][4] = 15 mais d[4][0] = 7), ce qui est sans doute une faute de frappe. Dans ma
version, `choisir_prochain_objet` a une valeur de secours et `calculer_probabilites` gère le cas
où la somme des probabilités est nulle.

### 3) Résultats

Sur P01, les deux algorithmes trouvent l'optimum **309 à tous les coups**, en quelques itérations.
Ce n'est pas surprenant avec seulement 1 024 sacs possibles.

Sur l'instance corrélée de 50 objets, avec 20 graines et à peu près le même nombre de sacs
évalués (4 530 pour le PSO, 5 000 pour l'ACO) :

![PSO contre ACO](figures/sac_pso_vs_aco.png)

| | moyenne | pire | meilleur | optimum atteint |
|---|---|---|---|---|
| glouton (V/p) | 1528 | – | – | non |
| PSO binaire | 1578,6 | 1570 | 1591 | 0 / 20 |
| colonie de fourmis | 1591,9 | 1590 | 1592 | **18 / 20** |

Les deux métaheuristiques battent largement le glouton, mais **la colonie de fourmis est nettement
meilleure ici**. Mon explication : chaque fourmi construit son sac avec l'information du problème
(η = V/p) **et** l'expérience de la colonie (τ), et elle ne produit que des sacs valides. Le PSO
binaire, lui, ne connaît pas les objets : il tire des bits, et c'est la réparation qui corrige
après coup. Sa courbe progresse encore, mais très lentement : 1572 en moyenne à l'itération 50,
1578,6 à l'itération 150.

**La mémoire des fourmis.** En suivant les phéromones au fil des itérations, on voit la colonie
« apprendre » quels objets font partie de l'optimum :

![Phéromones](figures/sac_pheromones.png)

Les 34 objets de l'optimum trouvé par la programmation dynamique (au-dessus du trait blanc)
concentrent les phéromones. Une ligne plus claire que les autres apparaît juste sous le trait : c'est
l'objet 45 (poids 44). En vérifiant, j'ai découvert que **le problème a plusieurs optimums** : le
meilleur sac qui contient l'objet 45 vaut lui aussi 1592. La colonie ne se trompe donc pas, elle
hésite entre deux solutions optimales différentes.

**Le rôle de β.** β règle l'importance de la visibilité V/p par rapport aux phéromones :

![Influence de beta](figures/sac_aco_beta.png)

| β | 0 | 1 | 2 | 3 | 5 |
|---|---|---|---|---|---|
| optimum atteint | 0 % | 35 % | 90 % | 100 % | 100 % |
| moyenne | 1582,8 | 1588,8 | 1591,8 | 1592 | 1592 |

Avec β = 0, les fourmis n'utilisent que les phéromones et avancent presque à l'aveugle au début.
Elles restent bloquées autour de 1583. Plus β augmente, plus elles exploitent l'information du
problème. Pourtant, β très grand revient presque à faire du glouton, qui plafonne à 1528. À mon
avis, si l'ACO avec β = 5 fait mieux, c'est grâce au premier objet tiré au hasard et à la part
d'aléatoire qui reste dans le choix : chaque fourmi fait un glouton « légèrement perturbé », et
les phéromones retiennent les meilleures perturbations.

### Limites

- Sur une si petite instance, la programmation dynamique résout le problème exactement en une
  fraction de seconde. Les métaheuristiques deviennent indispensables quand C est très grand (la
  programmation dynamique coûte O(n·C)) ou quand le problème a plusieurs contraintes.
- Le PSO binaire pourrait être amélioré avec une réparation qui **rajoute** aussi des objets
  après en avoir retiré, ou avec une recherche locale. Je ne l'ai pas fait, pour que la
  comparaison reste honnête : la réparation corrige, elle n'optimise pas à la place de
  l'algorithme.
- Les paramètres (α, β, ρ, nombre de fourmis, inertie…) n'ont été réglés que grossièrement ;
  comme le disait déjà le support du TD3, il ne faut jamais se limiter à une seule valeur.
