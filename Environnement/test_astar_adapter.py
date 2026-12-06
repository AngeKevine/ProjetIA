from astar_adapter import chercher_chemin
from environnement import Environnement, creer_environnement

env = creer_environnement()
depart = (2, 1)
chemin = chercher_chemin(env, depart, (2, 3))
assert chemin is not None and len(chemin) == 4 and chemin[-1] == (2, 3)
precedente = depart
for case in chemin:
    assert env.case_libre(case)
    assert abs(case[0] - precedente[0]) + abs(case[1] - precedente[1]) == 1
    precedente = case

env_bloque = Environnement(3, 3, [(0, 1), (1, 0)], [], [])
assert chercher_chemin(env_bloque, (0, 0), (2, 2)) is None
assert chercher_chemin(env, (1, 0), (1, 0)) == []

vers_depot = chercher_chemin(env, (1, 5), (5, 4))
assert vers_depot is not None and len(vers_depot) == 5
assert vers_depot[-1] == (5, 4) and (5, 5) not in vers_depot
print("Quatre tests A* réussis. Chemin vers le dépôt de R1 :", vers_depot)
