"""Conversion entre l'environnement de simulation et le terrain de recherche A*."""
import sys
from pathlib import Path

# Les scripts du projet peuvent être lancés depuis le dossier Environnement.
racine = str(Path(__file__).resolve().parents[1])
if racine not in sys.path:
    sys.path.insert(0, racine)

from miniProjetPyth_IA.modelistationEnv import Depot, Obstacle, ParcourHeuristiq, Robot, Terrain


class ParcoursAStar(ParcourHeuristiq):
    def successeursNoeud(self, noeud):
        """À coût égal, explorer les voisins horizontaux en premier."""
        voisins = super().successeursNoeud(noeud)
        return sorted(voisins, key=lambda voisin: voisin.ligne != noeud.ligne)


def chercher_chemin(env, depart, but):
    """Renvoie les cases à parcourir, ou None si la cible est inaccessible."""
    if not env.case_libre(depart) or not env.case_libre(but):
        return None

    terrain = Terrain(env.lignes, env.colonnes)
    for ligne, col in env.obstacles:
        terrain.matrice[ligne][col] = Obstacle("#", ligne, col)

    cible = Depot("Cible", *but)
    robot = Robot(0, 0, "Recherche", cible, *depart, charges=[])
    chemin = ParcoursAStar(robot, terrain).solutionHeuristq()
    if chemin is None:
        return None
    return [(noeud.ligne, noeud.col) for noeud in chemin[1:]]
