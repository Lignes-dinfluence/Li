from copy import deepcopy
from structure_de_base import Poutre, Appui
from decoupe_la_structure_moment import decouper_poutres
from verification_moment import verifier_et_synchroniser_moment
from demi_droite_moment import traiter_demi_droites_apres_decoupe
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

def tracer_LI(xs, ys, abscisse_section):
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

def enveloppe_moment_charges_reparties_analytique(
    demi_droites, longueurs_charges, intensites, positions_rel, longueur_structure, pas=0.01
):
    """
    Calcule le moment maximal POSITIF et le moment minimal NÉGATIF générés
    par un train de N charges réparties mobiles (ou une seule), avec aire algébrique totale.
    - demi_droites : liste des segments de la LI
    - longueurs_charges : liste des longueurs de chaque charge
    - intensites : liste des intensités (en kN/m)
    - positions_rel : positions relatives des débuts de chaque charge dans le train (première à 0)
    - longueur_structure : longueur totale de la poutre
    - pas : pas de balayage
    Retourne : (moment_max, configs_max), (moment_min, configs_min)
    """
    n = len(longueurs_charges)
    x_debut = - (positions_rel[-1] + longueurs_charges[-1])
    x_fin = longueur_structure - (positions_rel[0] + longueurs_charges[0])
    x_positions = np.arange(x_debut, x_fin + pas/2, pas)



    moment_max = 0
    moment_min = 0
    configs_max = []
    configs_min = []

    for x_train in x_positions:
        moment_total = 0
        config_abs = []
        for i in range(n):
            xi_debut = x_train + positions_rel[i]
            xi_fin = xi_debut + longueurs_charges[i]
            xi_debut = max(0, xi_debut)
            xi_fin = min(longueur_structure, xi_fin)
            config_abs.append(xi_debut)
            integrale = integrale_LI_analytique_totale(demi_droites, xi_debut, xi_fin)
            moment_total += intensites[i] * integrale
        # Max positif
        if moment_total > moment_max + 1e-6:
            moment_max = moment_total
            configs_max = [config_abs]
        elif abs(moment_total - moment_max) < 1e-6:
            configs_max.append(config_abs)
        # Min négatif
        if moment_total < moment_min - 1e-6:
            moment_min = moment_total
            configs_min = [config_abs]
        elif abs(moment_total - moment_min) < 1e-6:
            configs_min.append(config_abs)

    return (moment_max, configs_max), (moment_min, configs_min)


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
        poutres_decoupees = decouper_poutres(deepcopy(poutres_base), abscisse_section)
        verifier_et_synchroniser_moment(poutres_decoupees)
        demi_droites = traiter_demi_droites_apres_decoupe(poutres_decoupees, abscisse_section)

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

        # ------- NOUVEAU BLOC UNIFIE -----------
        rep_repartie = input("\nCalcul du moment max/min : Nombre de charges réparties (1 = unique, 2+ = train, 0/rien = ignorer) : ").strip()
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
            # Calcul de l’enveloppe (max ET min)
            (momax, configs_max), (momin, configs_min) = enveloppe_moment_charges_reparties_analytique(
                demi_droites, longueurs_charges, intensites, positions_rel, longueur_structure, pas=0.01)

            # Affichage du maximum
            print(f"\n>>> Moment maximal : {momax:.2f} kN·m")
            if configs_max:
                print("Positions de début des charges :")
                for conf in configs_max:
                    print("  -", ", ".join(f"{x:.2f} m" for x in conf))
            else:
                print("Aucune configuration ne donne de maximum.")

            # Affichage du minimum
            print(f"\n>>> Moment minimal : {momin:.2f} kN·m")
            if configs_min:
                print("Positions de début des charges :")
                for conf in configs_min:
                    print("  -", ", ".join(f"{x:.2f} m" for x in conf))
            else:
                print("Aucune configuration ne donne de minimum.")


        else:
            print("Aucun calcul de moment effectué.")

        rep = input("\nVoulez-vous refaire une coupe sur une AUTRE section ? (o/n) : ").strip().lower()
        if rep != "o":
            break


if __name__ == "__main__":
    main()
