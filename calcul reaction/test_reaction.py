from copy import deepcopy
from structure_de_base_pour_le_test import Poutre, Appui
from supprimer_appui import supprimer_appui_a_la_section
from verification_reaction import verifier_et_synchroniser_reaction
from demi_droite_reaction import traiter_demi_droites_reaction
# ... (autres imports éventuels)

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

def section_a_appui(poutres, abscisse):
    for poutre in poutres:
        for appui in poutre.appuis:
            if appui.position == abscisse:
                return True
    return False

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

    print("\n=== Résumé de toutes les poutres AVANT suppression ===")
    for i, poutre in enumerate(poutres):
        print(f"\n--- Poutre {i+1} ---")
        poutre.afficher_infos()

    # === Ici, on fige la base, tout de suite après la création de la structure
    poutres_base = deepcopy(poutres)

    while True:
        abscisse_section = demander_float("\nÀ quelle abscisse veux-tu supprimer un appui ? ")

        # Vérification AVANT suppression
        if not section_a_appui(poutres_base, abscisse_section):
            print("Il n'y a pas d'appui à cette section, recommence.")
            continue

        poutres_modifiees = supprimer_appui_a_la_section(deepcopy(poutres_base), abscisse_section)

        print("\n=== Résumé des poutres APRÈS suppression d'appui ===")
        for i, poutre in enumerate(poutres_modifiees):
            print(f"\n--- Poutre {i+1} ---")
            poutre.afficher_infos()
            
        verifier_et_synchroniser_reaction(poutres_modifiees)

        print("\n=== Résumé des poutres APRÈS vérification ===")
        for i, poutre in enumerate(poutres_modifiees):
            print(f"\n--- Poutre {i+1} ---")
            poutre.afficher_infos()

        # --- Après la vérification, ajoute le traitement des demi-droites ---
        demi_droites = traiter_demi_droites_reaction(poutres_modifiees, abscisse_section)

        print("\n=== Équations des demi-droites de la réaction ===")
        for i, demi in enumerate(demi_droites):
            if demi.eq_known:
                print(f"Demi-droite {i+1} [{demi.x_start} ; {demi.x_end}]: y(x) = ", end='')
                if demi.m == 0:
                    print(f"{demi.y_p}")
                else:
                    print(f"{demi.m} * (x - {demi.x_p}) + {demi.y_p}")
            else:
                print(f"Demi-droite {i+1} [{demi.x_start} ; {demi.x_end}]: équation non déterminée.")

        tracer_segments_avance(segments=demi_droites, poutres=poutres_modifiees, abscisse_section=abscisse_section)
        
        rep = input("\nVoulez-vous supprimer un autre appui ? (o/n) : ").strip().lower()
        if rep != "o":
            break

import matplotlib.pyplot as plt

def tracer_segments_avance(segments, poutres, abscisse_section=None, titre="Ligne d'influences"):
    plt.figure(figsize=(10, 4))
    y_offset_appui = -0.25  # Décalage vertical sous la base pour les cercles d'appui
    y_offset_extrem = 0  # Pour les extrémités
    # 1. Tracer base y=0 pour chaque poutre
    for poutre in poutres:
        plt.plot([poutre.abscisse_depart, poutre.abscisse_arrivee], [0, 0], 'black', linestyle='--', alpha=1, linewidth=1)

    # 2. Tracer la vraie droite de chaque segment
    for i, seg in enumerate(segments):
        x0, x1 = seg.x_start, seg.x_end
        if seg.eq_known and seg.eq is not None:
            x_vals = [x0, x1]
            y_vals = [seg.eq(x0), seg.eq(x1)]
            plt.plot(x_vals, y_vals, marker='o', label=f"Corps {i+1}", linewidth=2)
            plt.text((x0+x1)/2, (y_vals[0]+y_vals[1])/2, f"{i+1}", fontsize=10, color='gray')
        else:
            plt.plot([x0, x1], [0, 0], 'r--', label=f"Indéterminé {i+1}")

    # 3. Grand cercle noir sur la section (si précisé)
    if abscisse_section is not None:
        plt.scatter([abscisse_section], [0], s=200, c='black', marker='o', zorder=10, label="Section")
        
    # Calcul extrémités globales pour encastrement
    abscisses_extremes = [p.abscisse_depart for p in poutres] + [p.abscisse_arrivee for p in poutres]
    abscisse_min = min(abscisses_extremes)
    abscisse_max = max(abscisses_extremes)
    eps = 1e-8  # tolérance
    # 4. Appuis spéciaux (par type) sur chaque poutre
    for poutre in poutres:
     for appui in poutre.appuis:
        x_appui = appui.position
        # Réglages verticaux
        y_cercle = 0
        y_triangle = y_cercle - 0.2
        y_ligne = y_triangle - 0.2

        if appui.type_appui == "simple":
            # Cercle noir sur la base
            plt.scatter([x_appui], [y_cercle], marker='o', color='k', s=40, zorder=13)
            # Triangle noir en dessous du cercle
            plt.scatter([x_appui], [y_triangle], marker='^', color='k', s=90, zorder=13)
            # Ligne horizontale sous le triangle
            plt.plot([x_appui-0.1, x_appui+0.1], [y_ligne, y_ligne], color='k', linewidth=2, zorder=14)

        elif appui.type_appui == "double":
            # Cercle noir sur la base
            plt.scatter([x_appui], [y_cercle], marker='o', color='k', s=40, zorder=13)
            # Triangle noir en dessous du cercle
            plt.scatter([x_appui], [y_triangle], marker='^', color='k', s=90, zorder=13)
            # Ligne horizontale sous le triangle
            plt.plot([x_appui-0.1, x_appui+0.1], [y_ligne, y_ligne], color='k', linewidth=2, zorder=14)
            # Plusieurs petites barres verticales le long de la ligne
            for dx in [-0.08, 0, 0.08]:
                plt.plot([x_appui+dx, x_appui+dx], [y_ligne, y_ligne-0.07], color='k', linewidth=2, zorder=15)

        elif appui.type_appui == "encastrement":
             # Position verticale
                y_base = -0.3
                y_top = y_base + 0.6
                # Barre verticale épaisse à l'appui
                plt.plot([x_appui, x_appui], [y_base, y_top], color='k', linewidth=4, zorder=16)
                # Petites barres horizontales
                n_bars = 7
                dy = 0.1
                if abs(x_appui - abscisse_min) < eps:
                    # Début : horizontales à gauche
                    for k in range(n_bars):
                        y = y_base + k*dy
                        plt.plot([x_appui - 0.18, x_appui], [y, y], color='k', linewidth=2, zorder=17)
                elif abs(x_appui - abscisse_max) < eps:
                    # Fin : horizontales à droite
                    for k in range(n_bars):
                        y = y_base + k*dy
                        plt.plot([x_appui, x_appui + 0.18], [y, y], color='k', linewidth=2, zorder=17)
                else:
                    # Optionnel : encastrement au milieu, barre verticale seule
                    plt.plot([x_appui, x_appui], [y_base, y_top], color='k', linewidth=4, zorder=16)


    # 5. Cercles blancs UNIQUEMENT sur les extrémités internes (entre poutres)
    extremites = set()
    for poutre in poutres:
        extremites.add(poutre.abscisse_depart)
        extremites.add(poutre.abscisse_arrivee)
    sorted_extremites = sorted(extremites)
    # On ignore la toute première et la toute dernière extrémité
    for x_ext in sorted_extremites[1:-1]:
        plt.scatter([x_ext], [y_offset_extrem], marker='o', color='white', edgecolors='k', s=80, zorder=8, linewidths=2)

    
    plt.xlabel("x")
    plt.ylabel("y")
    plt.title(titre)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    main()
