from copy import deepcopy
from structure_de_base_ef import Poutre, Appui
from decoupe_provi import decouper_poutres_tranchant
from verfi import verifier_et_synchroniser_tranchant
from demi_droite_prvi import traiter_demi_droites_apres_decoupe
import matplotlib.pyplot as plt
import numpy as np

# ============================ UTILITAIRES ============================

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

def demander_n_charges_reparties(N=None):
    if N is None:
        N = demander_int("Combien de charges réparties dans le train ? ")
    longueurs = []
    intensites = []
    positions_rel = [0.0]
    for i in range(N):
        print(f"\n--- Charge répartie {i+1} ---")
        l = demander_float(f"  Longueur de la charge répartie {i+1} (m) : ")
        q = demander_float(f"  Intensité de la charge répartie {i+1} (kN/m) : ")
        longueurs.append(l)
        intensites.append(q)
        if i < N-1:
            d = demander_float(f"  Distance entre la fin de la charge {i+1} et le début de la charge {i+2} (m) : ")
            positions_rel.append(positions_rel[-1] + l + d)
    print("\nRésumé du train de charges réparties saisi :")
    for i in range(N):
        print(f"  Charge {i+1} : Position relative = {positions_rel[i]:.2f} m, Longueur = {longueurs[i]:.2f} m, Intensité = {intensites[i]:.2f} kN/m")
    return longueurs, intensites, positions_rel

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

def integrale_LI_analytique_totale(demi_droites, a, b):
    """
    Calcule l'intégrale analytique de la LI sur l'intervalle [a, b],
    en prenant TOUTE la surface (positive et négative).
    """
    total = 0.0
    for seg in demi_droites:
        start = max(seg.x_start, a)
        end = min(seg.x_end, b)
        if end <= start:
            continue
        if seg.m != 0:
            a1 = seg.m / 2 * (end**2 - start**2)
            a2 = (seg.y_p - seg.m*seg.x_p) * (end - start)
            total += a1 + a2
        else:
            total += seg.y_p * (end - start)
    return total

def enveloppe_tranchant_charges_reparties_analytique(
    demi_droites, longueurs_charges, intensites, positions_rel, longueur_structure, pas=0.01
):
    """
    Calcule l'effort tranchant maximal POSITIF et minimal NÉGATIF générés
    par un train de N charges réparties mobiles (ou une seule), avec aire algébrique totale.
    """
    n = len(longueurs_charges)
    x_debut = - (positions_rel[-1] + longueurs_charges[-1])
    x_fin = longueur_structure - (positions_rel[0] + longueurs_charges[0])
    x_positions = np.arange(x_debut, x_fin + pas/2, pas)

    tranchant_max = None
    tranchant_min = None
    configs_max = []
    configs_min = []

    for x_train in x_positions:
        tranchant_total = 0
        config_abs = []
        for i in range(n):
            xi_debut = x_train + positions_rel[i]
            xi_fin = xi_debut + longueurs_charges[i]
            xi_debut = max(0, xi_debut)
            xi_fin = min(longueur_structure, xi_fin)
            config_abs.append(xi_debut)
            integrale = integrale_LI_analytique_totale(demi_droites, xi_debut, xi_fin)
            tranchant_total += intensites[i] * integrale
        # Max positif
        if (tranchant_max is None) or (tranchant_total > tranchant_max + 1e-6):
            tranchant_max = tranchant_total
            configs_max = [config_abs]
        elif abs(tranchant_total - tranchant_max) < 1e-6:
            configs_max.append(config_abs)
        # Min négatif
        if (tranchant_min is None) or (tranchant_total < tranchant_min - 1e-6):
            tranchant_min = tranchant_total
            configs_min = [config_abs]
        elif abs(tranchant_total - tranchant_min) < 1e-6:
            configs_min.append(config_abs)

    return (tranchant_max, configs_max), (tranchant_min, configs_min)

# ========================== MAIN =============================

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

        # === CHARGES RÉPARTIES : ENVELOPPE EFFORT TRANCHANT ===
        rep_repartie = input("\nCalcul de l'effort tranchant max/min : Nombre de charges réparties (1 = unique, 2+ = train, 0/rien = ignorer) : ").strip()
        if rep_repartie.isdigit() and int(rep_repartie) >= 1:
            N = int(rep_repartie)
            longueur_structure = max(p.abscisse_arrivee for p in poutres)
            if N == 1:
                l_charge = demander_float("Longueur de la charge répartie (m) : ")
                q = demander_float("Intensité de la charge répartie (kN/m) : ")
                longueurs_charges = [l_charge]
                intensites = [q]
                positions_rel = [0.0]
            else:
                longueurs_charges, intensites, positions_rel = demander_n_charges_reparties(N)

            (tmax, configs_max), (tmin, configs_min) = enveloppe_tranchant_charges_reparties_analytique(
                demi_droites, longueurs_charges, intensites, positions_rel, longueur_structure, pas=0.01)

            print(f"\n>>> Effort tranchant maximal : {tmax:.2f} kN")
            if configs_max:
                print("Positions de début des charges :")
                for conf in configs_max:
                    print("  -", ", ".join(f"{x:.2f} m" for x in conf))
            else:
                print("Aucune configuration ne donne de maximum.")

            print(f"\n>>> Effort tranchant minimal : {tmin:.2f} kN")
            if configs_min:
                print("Positions de début des charges :")
                for conf in configs_min:
                    print("  -", ", ".join(f"{x:.2f} m" for x in conf))
            else:
                print("Aucune configuration ne donne de minimum.")

        else:
            print("Aucun calcul d'effort tranchant effectué.")

        rep = input("\nVoulez-vous refaire une coupe sur une AUTRE section ? (o/n) : ").strip().lower()
        if rep != "o":
            break

if __name__ == "__main__":
    main()