from environnement import creer_environnement
from astar_adapter import chercher_chemin
from sma import coordonner_deplacements, mettre_a_jour_blocage
from csp import resoudre_csp
from logique import creer_faits, decider
# Cette fonction transforme automatiquement les objets Robot en un dictionnaire que notre SMA sait utiliser.

def recuperer_positions(robots):
    positions = {}

    for robot in robots:
        positions[robot.nom] = robot.position

    return positions
#On calcule la différence entre la position actuelle et la destination:
def deplacer_vers(terrain, robot, destination):
    return terrain.deplacer(robot, destination)
#Relier le SMA aux déplacements
#exécuter_deplacements : prend les destinations souhaités par les robots ,demande quels déplacements sont autorisés.
def executer_deplacements(terrain, intentions):
# donne la liste des robots:
    robots = terrain.robots

    positions = recuperer_positions(robots)
#reçoit les positions actuelles et les destinations souhaitées.
    autorisations = coordonner_deplacements(
        positions, intentions
    )
#crée un dictionnaire vide pour chaque robot.
    resultats = {}

    for robot in robots:

        if autorisations.get(robot.nom, False):

            resultats[robot.nom] = deplacer_vers(
                terrain, robot, intentions[robot.nom]
            )

        else:
            resultats[robot.nom] = False

    return resultats
#Programmer la boucle:
def simuler_chemins(terrain, chemins, max_tours=50):

    chemins_restants = {
        nom: list(chemin)
        for nom, chemin in chemins.items()
    }

    compteur = 0
#Numérote les tours de 1 à max_tours, qui vaut 50 par défaut.
    for tour in range(1, max_tours + 1):

        if not any(chemins_restants.values()):
            return "CHEMINS_TERMINES"

        print("\nTour", tour)

        intentions = {}

        for nom, chemin in chemins_restants.items():

            if chemin:
                intentions[nom] = chemin[0]
            else:
                intentions[nom] = None

        resultats = executer_deplacements(
            terrain, intentions
        )

        for nom, deplacement in resultats.items():

            if deplacement:
                chemins_restants[nom].pop(0) # Si le déplacement a été effectué, on supprime la première destination du chemin restant du robot.

        progression = any(resultats.values())

        compteur, blocage = mettre_a_jour_blocage(
            compteur, progression
        )

        print("Intentions :", intentions)
        print("Déplacements :", resultats)
        print("Positions :", recuperer_positions(
            terrain.robots
        ))

        if blocage:
            print("Blocage persistant détecté !")
            return "BLOCAGE"

        if not any(chemins_restants.values()):
            return "CHEMINS_TERMINES"

    return "LIMITE_TOURS" #S"	Le nombre maximal de tours a été atteint et il reste des étapes à parcourir.
# Initialisation de la simulation avec le CSP et la logique
def initialiser_simulation(env):

    affectation = resoudre_csp(
        env.robots, env.materiaux
    )

    if affectation is None:
        print("CSP insoluble")
        return None, None

    faits = creer_faits(
        env.robots, env.materiaux, affectation
    )

    return affectation, faits

def recuperer_decisions(env, faits):

    decisions = {}

    for robot in env.robots:

        action, regle = decider(robot.nom, faits)

        decisions[robot.nom] = action

        print(robot.nom, ":", regle)

    return decisions

def executer_tour_livraison(env, faits, materiaux_par_nom):
    """Applique une action par robot et indique si le tour a fait progresser la mission."""
    decisions = recuperer_decisions(env, faits)
    intentions = {}
    manutention = False

    for robot in env.robots:
        action, cible = decisions[robot.nom]
        if action == "aller":
            chemin = chercher_chemin(env, robot.position, cible)
            if chemin:
                intentions[robot.nom] = chemin[0]
        elif action == "charger":
            if env.charger(robot, materiaux_par_nom[cible]):
                manutention = True
        elif action == "decharger":
            if env.decharger(robot):
                manutention = True

    # Le SMA arbitre toutes les intentions avant le premier déplacement.
    deplacements = executer_deplacements(env, intentions)
    return manutention or any(deplacements.values())


def simuler_livraison(env, max_tours=50):
    """Renvoie le résultat et le nombre de tours joués."""
    if all(m.etat == "livre" for m in env.materiaux):
        return "LIVRAISON_TERMINEE", 0

    affectation, faits = initialiser_simulation(env)
    if affectation is None:
        return "CSP_INSOLUBLE", 0

    materiaux_par_nom = {m.nom: m for m in env.materiaux}
    compteur = 0
    tours_joues = 0
    for tours_joues in range(1, max_tours + 1):
        print("\nTour", tours_joues)
        progression = executer_tour_livraison(env, faits, materiaux_par_nom)
        print("Positions :", recuperer_positions(env.robots))

        if all(m.etat == "livre" for m in env.materiaux):
            return "LIVRAISON_TERMINEE", tours_joues
        compteur, blocage = mettre_a_jour_blocage(compteur, progression)
        if blocage:
            return "BLOCAGE", tours_joues

        # Les règles du prochain tour liront les positions et les charges réelles.
        faits = creer_faits(env.robots, env.materiaux, affectation)

    return "LIMITE_TOURS", tours_joues


if __name__ == "__main__":
    env = creer_environnement()
    resultat, tours = simuler_livraison(env)
    print("Résultat final :", resultat, "en", tours, "tours")
