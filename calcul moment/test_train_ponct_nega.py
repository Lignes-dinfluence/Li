from copy import deepcopy
from structure_de_base import Poutre, Appui
from decoupe_la_structure_moment import decouper_poutres
from verification_moment import verifier_et_synchroniser_moment
from demi_droite_moment import traiter_demi_droites_apres_decoupe
import matplotlib.pyplot as plt
import numpy as np

# ============================
# === Fonctions utilitaires ===
# ============================

def demander_float(msg):
    """Demande à l'utilisateur un flottant avec gestion d'erreur."""
    while True:
        try:
            return float(input(msg))
        except ValueError:
            print("Valeur invalide, recommence.")

def demander_int(msg):
    """Demande à l'utilisateur un entier avec gestion d'erreur."""
    while True:
        try:
            return int(input(msg))
        except ValueError:
            print("Entier attendu, recommence.")

def saisir_appuis():
    """Saisie des appuis pour une poutre donnée (type et position)."""
    appuis = []
    n = demander_int("  Combien d'appuis pour cette poutre ? ")
    for i in range(n):
        print(f"    --- Appui {i+1} ---")
        type_appui = input("    Type d'appui (simple/double/encastrement) : ").strip().lower()
        pos = demander_float("    Position de l'appui (abscisse) : ")
        appuis.append(Appui(type_appui, pos))
    return appuis

def demander_charges_utilisateur():
    """
    Saisie du train de charges:
    - Demande le nombre de charges
    - Pour la première charge: intensité seule (position = 0)
    - Pour chaque suivante: distance par rapport à la précédente + intensité
    Retourne: positions relatives, intensités
    """
    n = demander_int("Combien de charges ponctuelles dans le train ? ")
    positions_rel = [0.0]   # Première charge à 0 (origine du train)
    intensites = []
    # Saisie de la première charge
    P = demander_float("  Intensité de la charge 1 (kN) : ")
    intensites.append(P)
    # Saisie des suivantes
    for i in range(1, n):
        while True:
            d = demander_float(f"  Distance entre la charge {i} et la charge {i+1} (m) : ")
            if d <= 0:
                print("  La distance doit être strictement positive.")
                continue
            break
        positions_rel.append(positions_rel[-1] + d)
        while True:
            P = demander_float(f"  Intensité de la charge {i+1} (kN) : ")
            if P <= 0:
                print("  L'intensité doit être positive ou nulle.")
                continue
            break
        intensites.append(P)
    print("\nRésumé du train de charges saisi :")
    for i in range(n):
        print(f"  Charge {i+1} : Position = {positions_rel[i]} m, Intensité = {intensites[i]} kN")
    return positions_rel, intensites

def get_LI_at_x(demi_droites, x):
    """Retourne la valeur de la ligne d'influence à x (trouve le bon segment)."""
    for seg in demi_droites:
        if seg.x_start <= x < seg.x_end:
            return seg.eq(x)
    # Cas extrémité droite :
    if abs(x - demi_droites[-1].x_end) < 1e-9:
        return demi_droites[-1].eq(x)
    # Si x hors de la structure, retour 0
    return 0.0

def tracer_LI(xs, ys, abscisse_section):
    """Trace la ligne d'influence du moment sur la structure."""
    plt.figure(figsize=(10, 4))
    plt.plot(xs, ys, label="Ligne d'influence du moment", linewidth=2)
    plt.scatter([abscisse_section], [0], s=200, c='black', marker='o', zorder=10, label="Section")
    plt.xlabel("x [m]")
    plt.ylabel("Ligne d'influence du moment")
    plt.title("Ligne d'influence du moment fléchissant")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()

def enveloppe_min_train_charges(xs_grille, li_grille, positions_rel, intensites, longueur_structure, pas=0.1):
    """
    Calcule l'enveloppe minimale générée par un train de charges sur une section donnée.
    xs_grille, li_grille : grille régulière de la LI et ses valeurs
    positions_rel : positions relatives des charges (dans le train)
    intensites : intensités des charges
    longueur_structure : longueur totale de la poutre
    pas : pas de balayage du train
    Retourne : min_effort, positions_charges_min_list
    """
    position_depart = -positions_rel[-1]  # la plus à droite “rentre” à gauche
    position_fin = longueur_structure - (positions_rel[0])  # la plus à gauche “finit” à droite
    x_trains = np.arange(position_depart, position_fin + pas/2, pas)

    min_effort = 0
    positions_charges_min_list = []
    for x_train in x_trains:
        effort_total = 0
        li_charges = []
        positions_charges = []
        for i in range(len(positions_rel)):
            xi = x_train + positions_rel[i]
            positions_charges.append(xi)
            if 0 <= xi <= longueur_structure:
                li_val = np.interp(xi, xs_grille, li_grille)
                li_charges.append(li_val)
                effort_total += li_val * intensites[i]
            else:
                li_charges.append(0)
        if any(l < 0 for l in li_charges):
            if effort_total < min_effort:
                min_effort = effort_total
                positions_charges_min_list = [positions_charges]
            elif effort_total == min_effort:
                positions_charges_min_list.append(positions_charges)

    # === Test manuel pile au bord (dernière charge pile à l'extrémité droite) ===
    x_train_last = longueur_structure - positions_rel[-1]
    positions_charges = [x_train_last + pr for pr in positions_rel]
    effort_total = 0
    li_charges = []
    for i, xi in enumerate(positions_charges):
        if 0 <= xi <= longueur_structure:
            li_val = np.interp(xi, xs_grille, li_grille)
            li_charges.append(li_val)
            effort_total += li_val * intensites[i]
        else:
            li_charges.append(0)
    if any(l < 0 for l in li_charges):
        if effort_total < min_effort:
            min_effort = effort_total
            positions_charges_min_list = [positions_charges]
        elif effort_total == min_effort:
            positions_charges_min_list.append(positions_charges)

    return min_effort, positions_charges_min_list


# ===========================
# === Programme principal ===
# ===========================

def main():
    poutres = []
    nb_poutres = demander_int("Combien de poutres à créer ? ")
    for i in range(nb_poutres):
        print(f"\n=== Poutre {i+1} ===")
        x0 = demander_float("  Abscisse de départ : ")
        x1 = demander_float("  Abscisse d'arrivée : ")
        appuis = saisir_appuis()
        poutre = Poutre(x0, x1, appuis)
        poutres.append(poutre)

    print("\n=== Résumé de toutes les poutres ===")
    for i, poutre in enumerate(poutres):
        print(f"\n--- Poutre {i+1} ---")
        poutre.afficher_infos()
    poutres_base = deepcopy(poutres)  # Pour éviter les modifications lors des découpes successives

    while True:
        # ===== Demande de la section à étudier (abscisse de la coupe) =====
        abscisse_section = demander_float("\nÀ quelle abscisse veux-tu découper la structure ? ")
        # Découpe la structure, synchronise, construit la LI segmentée
        poutres_decoupees = decouper_poutres(deepcopy(poutres_base), abscisse_section)
        verifier_et_synchroniser_moment(poutres_decoupees)
        demi_droites = traiter_demi_droites_apres_decoupe(poutres_decoupees, abscisse_section)

        # Affiche les équations sur chaque segment
        print("\n=== Équations obtenues sur chaque segment ===")
        for i, seg in enumerate(demi_droites):
            if seg.eq_known:
                print(f"Segment {i+1} [{seg.x_start} ; {seg.x_end}]: y(x) = ", end='')
                if seg.m == 0:
                    print(f"{seg.y_p}")
                else:
                    print(f"{seg.m} * (x - {seg.x_p}) + {seg.y_p}")
            else:
                print(f"Segment {i+1} [{seg.x_start} ; {seg.x_end}]: équation non déterminée.")

        # Tracé de la ligne d'influence
        x_start = min(p.abscisse_depart for p in poutres)
        x_end   = max(p.abscisse_arrivee for p in poutres)
        n_points = 200
        xs = [x_start + i*(x_end-x_start)/(n_points-1) for i in range(n_points)]
        ys = []
        for x in xs:
            y = 0
            for seg in demi_droites:
                if seg.x_start - 1e-9 <= x <= seg.x_end + 1e-9 and seg.eq_known and seg.eq is not None:
                    y = seg.eq(x)
            ys.append(y)
        tracer_LI(xs, ys, abscisse_section)

        # === Question train de charges ===
                # ... (Affichage des équations, tracé de la LI...)

        rep_moment = input("\nVeux-tu calculer le moment max pour un train de charges ponctuelles à CETTE section ? (o/n) : ").strip().lower()
        if rep_moment == "o":
            # <<< C’EST ICI qu’on prépare la grille pour la LI >>>
            longueur_structure = max(p.abscisse_arrivee for p in poutres)
            pas_grille = 0.01  # ou 0.005 si tu veux encore plus fin
            xs_grille = np.arange(0, longueur_structure + pas_grille/2, pas_grille)
            li_grille = np.array([get_LI_at_x(demi_droites, x) for x in xs_grille])

            # Maintenant, on fait la saisie des charges et le balayage
            positions_rel, intensites = demander_charges_utilisateur()
            min_effort, positions_charges_min_list = enveloppe_min_train_charges(
                xs_grille, li_grille, positions_rel, intensites, longueur_structure, pas=0.01)

            # === AFFICHAGE FINAL ===
            if not positions_charges_min_list:
                print("Aucune configuration n'a généré un maximum negative.")
            else:
                print(f"Moment maximum negative atteint : {min_effort:.2f}")
                print("Positions des charges lors du max :")
                for config in positions_charges_min_list:
                    print("  -", ", ".join(f"{pos:.2f} m" for pos in config))

        # Demande si on veut traiter une autre section
        rep = input("\nVoulez-vous refaire une coupe sur une AUTRE section ? (o/n) : ").strip().lower()
        if rep != "o":
            break

if __name__ == "__main__":
    main()