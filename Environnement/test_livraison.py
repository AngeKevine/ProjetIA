from unittest.mock import patch

from environnement import creer_environnement
from simulation import simuler_livraison

env = creer_environnement()
deplacer = env.deplacer


def verifier_deplacement(robot, destination):
    """Contrôle chaque mouvement réel, y compris entre deux fins de tour."""
    for autre in env.robots:
        if autre is not robot:
            assert destination != autre.position
    return deplacer(robot, destination)


with patch.object(env, "deplacer", side_effect=verifier_deplacement):
    resultat, tours = simuler_livraison(env)

assert resultat == "LIVRAISON_TERMINEE"
depots_attendus = {"M1": (5, 4), "M2": (5, 4), "M3": (5, 5), "M4": (5, 5)}
for materiau in env.materiaux:
    assert materiau.etat == "livre"
    assert materiau.position == depots_attendus[materiau.nom]
for robot in env.robots:
    assert robot.position == robot.depot
    assert robot.charge == 0 and robot.transportes == []

print(f"T5 réussi en {tours} tours : quatre matériaux livrés sans collision.")
