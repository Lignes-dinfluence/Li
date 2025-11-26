from copy import deepcopy
from structure_de_base_ef import Poutre, Appui
from decoupe_provi import decouper_poutres_tranchant
from verfi import verifier_et_synchroniser_tranchant
from demi_droite_prvi import traiter_demi_droites_apres_decoupe
import matplotlib.pyplot as plt
import numpy as np
from itertools import product

def demander_float(msg):
    while True:
        try:
            return float(input(msg))
        except ValueError:
            print("Valeur invalide, recommence.")

def demander_int(msg):
    while True:
        try:
            return int(input(msg))
        except ValueError:
            print("Entier attendu, recommence.")

def saisir_appuis():
    appuis = []
    n = demander_int("  Combien d'appuis pour cette poutre ? ")
    for i in range(n):
        print(f"    --- Appui {i+1} ---")
        type_appui = input("    Type d'appui (simple/double/encastrement) : ").strip().lower()
        pos = demander_float("    Position de l'appui (abscisse) : ")
        appuis.append(Appui(type_appui, pos))
    return appuis

def demander_charges_utilisateur():
    n = demander_int("Combien de charges ponctuelles dans le train ? ")
    positions_rel = [0.0]
    intensites = []
    P = demander_float("  Intensité de la charge 1 (kN) : ")
    intensites.append(P)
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
    for seg in demi_droites:
        if seg.x_start <= x < seg.x_end:
            return seg.eq(x)
    if abs(x - demi_droites[-1].x_end) < 1e-9:
        return demi_droites[-1].eq(x)
    return 0.0

def tracer_segments_tranchant(segments, poutres, abscisse_section=None, titre="Ligne d'influence Effort Tranchant"):
    plt.figure(figsize=(10, 4))
    for poutre in poutres:
        plt.plot([poutre.abscisse_depart, poutre.abscisse_arrivee], [0, 0], 'black', linestyle='--', alpha=1, linewidth=1)
    for i, seg in enumerate(segments):
        x0, x1 = seg.x_start, seg.x_end
        if seg.eq_known and seg.eq is not None:
            x_vals = [x0, x1]
            y_vals = [seg.eq(x0), seg.eq(x1)]
            plt.plot(x_vals, y_vals, marker='o', label=f"Corps {i+1}", linewidth=2)
            plt.text((x0 + x1) / 2, (y_vals[0] + y_vals[1]) / 2, f"{i + 1}", fontsize=10, color='gray')
        else:
            plt.plot([x0, x1], [0, 0], 'r--', label=f"Indéterminé {i+1}")
    if abscisse_section is not None:
        plt.scatter([abscisse_section], [0], s=200, c='black', marker='o', zorder=10, label="Section")
    plt.xlabel("x")
    plt.ylabel("Effort tranchant")
    plt.title(titre)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()

# --------------------------
# AJOUT FONCTION SPECIALE ICI

def valeurs_LI_speciaux(demi_droites, x):
    """Retourne [y_gauche, y_droite] si x est un point de jonction, sinon [y] classique"""
    vals = []
    eps = 1e-9
    for i, seg in enumerate(demi_droites):
        if abs(x - seg.x_start) < eps and i > 0:
            vals.append(demi_droites[i-1].eq(x))  # valeur juste avant (à gauche)
            vals.append(seg.eq(x))                # valeur juste après (à droite)
            return vals
        if seg.x_start <= x < seg.x_end:
            return [seg.eq(x)]
    # Cas pile sur la toute fin (extrémité)
    if abs(x - demi_droites[-1].x_end) < eps:
        return [demi_droites[-1].eq(x)]
    return [0.0]

def enveloppe_train_charges_speciaux(xs_grille, li_grille, positions_rel, intensites, longueur_structure, demi_droites, mode="max", pas=0.1):
    position_depart = -positions_rel[-1]
    position_fin = longueur_structure - positions_rel[0]
    x_trains = np.arange(position_depart, position_fin + pas/2, pas)
    extremum_effort = None
    positions_charges_list = []
    for x_train in x_trains:
        positions_charges = [x_train + p_rel for p_rel in positions_rel]
        # Génère pour chaque charge la ou les valeurs possibles (cas point spécial ou pas)
        li_charges_choices = []
        for xi in positions_charges:
            if 0 <= xi <= longueur_structure:
                vals = valeurs_LI_speciaux(demi_droites, xi)
                li_charges_choices.append(vals)
            else:
                li_charges_choices.append([0])
        # Produit cartésien de toutes les valeurs possibles (souvent 1 seule, parfois 2^n cas rares)
        for comb in product(*li_charges_choices):
            effort_total = sum(comb[i]*intensites[i] for i in range(len(comb)))
            if mode == "max":
                trigger = any(l > 0 for l in comb)
                better = extremum_effort is None or effort_total > extremum_effort
            else:
                trigger = any(l < 0 for l in comb)
                better = extremum_effort is None or effort_total < extremum_effort
            if trigger:
                if better:
                    extremum_effort = effort_total
                    positions_charges_list = [positions_charges]
                elif effort_total == extremum_effort:
                    positions_charges_list.append(positions_charges)
    return extremum_effort, positions_charges_list

# --------------------------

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

    poutres_base = deepcopy(poutres)

    while True:
        abscisse_section = demander_float("\nÀ quelle abscisse veux-tu découper la structure ? ")
        appui_sur_section = None
        section_est_sur_appui = False
        x_appui = None

        for poutre in poutres_base:
            for appui in poutre.appuis:
                if abs(appui.position - abscisse_section) < 1e-9:
                    section_est_sur_appui = True
                    x_appui = appui.position
                    break
            if section_est_sur_appui:
                break

        if section_est_sur_appui:
            abscisse_debut_globale = min(p.abscisse_depart for p in poutres_base)
            abscisse_fin_globale = max(p.abscisse_arrivee for p in poutres_base)
            if abs(x_appui - abscisse_debut_globale) < 1e-9:
                print(f"\nATTENTION : La section demandée ({abscisse_section}) est sur un appui situé à l'extrémité GAUCHE de la structure.")
                print("On enlève simplement l'appui à cette extrémité, aucun choix gauche/droite à faire.")
                appui_sur_section = None
            elif abs(x_appui - abscisse_fin_globale) < 1e-9:
                print(f"\nATTENTION : La section demandée ({abscisse_section}) est sur un appui situé à l'extrémité DROITE de la structure.")
                print("On enlève simplement l'appui à cette extrémité, aucun choix gauche/droite à faire.")
                appui_sur_section = None
            else:
                print(f"\nATTENTION : La section demandée ({abscisse_section}) correspond à un appui.")
                while True:
                    choix = input("Voulez-vous calculer l'effort tranchant à GAUCHE (g) ou à DROITE (d) de l'appui ? [g/d] : ").strip().lower()
                    if choix in ("g", "d"):
                        appui_sur_section = choix
                        break
                    else:
                        print("Réponse non reconnue. Veuillez saisir 'g' ou 'd'.")
        else:
            appui_sur_section = None

        poutres_decoupees = decouper_poutres_tranchant(
            deepcopy(poutres_base), abscisse_section, appui_sur_section
        )

        print("\n=== Résumé des poutres APRÈS découpe ===")
        for i, poutre in enumerate(poutres_decoupees):
            print(f"\n--- Poutre {i+1} ---")
            poutre.afficher_infos()

        index_gauche, index_droite = verifier_et_synchroniser_tranchant(poutres_decoupees, abscisse_section)

        print("\n=== Résumé des poutres APRÈS synchronisation ===")
        for i, poutre in enumerate(poutres_decoupees):
            print(f"\n--- Poutre {i+1} ---")
            poutre.afficher_infos()

        demi_droites = traiter_demi_droites_apres_decoupe(poutres_decoupees, abscisse_section, index_gauche, index_droite)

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

        tracer_segments_tranchant(segments=demi_droites, poutres=poutres_decoupees, abscisse_section=abscisse_section)

        # === ENVELOPPE TRAIN DE CHARGES ===
        rep_tranchant = input("\nVeux-tu calculer l'effort tranchant max/min pour un train de charges ponctuelles à CETTE section ? (o/n) : ").strip().lower()
        if rep_tranchant == "o":
            longueur_structure = max(p.abscisse_arrivee for p in poutres)
            pas_grille = 0.01
            xs_grille = np.arange(0, longueur_structure + pas_grille/2, pas_grille)
            li_grille = np.array([get_LI_at_x(demi_droites, x) for x in xs_grille])
            positions_rel, intensites = demander_charges_utilisateur()
            # Calcul du maximum
            max_effort, pos_max = enveloppe_train_charges_speciaux(xs_grille, li_grille, positions_rel, intensites, longueur_structure, demi_droites, mode="max", pas=0.01)
            # Calcul du minimum
            min_effort, pos_min = enveloppe_train_charges_speciaux(xs_grille, li_grille, positions_rel, intensites, longueur_structure, demi_droites, mode="min", pas=0.01)

            print(f"\n=== Résultats pour la section {abscisse_section:.2f} ===")
            if pos_max:
                print(f"Effort tranchant maximum : {max_effort:.2f}kN")
                print("Configuration charges (max) :", ", ".join(f"{x:.2f} m" for x in pos_max[0]))
            else:
                print("Aucun maximum trouvé.")
            if pos_min:
                print(f"Effort tranchant minimum : {min_effort:.2f}kN")
                print("Configuration charges (min) :", ", ".join(f"{x:.2f} m" for x in pos_min[0]))
            else:
                print("Aucun minimum trouvé.")

        rep = input("\nVoulez-vous refaire une coupe sur une AUTRE section ? (o/n) : ").strip().lower()
        if rep != "o":
            break

if __name__ == "__main__":
    main()
