from copy import deepcopy
from structure_de_base_ef import Poutre, Appui
from decoupe_provi import decouper_poutres_tranchant
from verfi import verifier_et_synchroniser_tranchant
from demi_droite_prvi import traiter_demi_droites_apres_decoupe
import matplotlib.pyplot as plt
import numpy as np
from itertools import product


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

def saisir_charges_mix():
    charges = []
    pos_courante = 0.0
    print("\nSaisie séquentielle des charges (ponctuelles ou réparties).")

    type_charge = input("Type de la charge 1 (r = répartie, p = ponctuelle) : ").strip().lower()
    if type_charge == 'r':
        longueur = demander_float("  Longueur de la charge répartie (m) : ")
        intensite = demander_float("  Intensité (kN/m) : ")
        charges.append({'type': 'r', 'pos_debut': pos_courante, 'pos_fin': pos_courante + longueur, 'intensite': intensite})
        pos_courante += longueur
    elif type_charge == 'p':
        intensite = demander_float("  Intensité de la charge ponctuelle (kN) : ")
        charges.append({'type': 'p', 'pos_debut': pos_courante, 'pos_fin': pos_courante, 'intensite': intensite})
    else:
        print("Type inconnu. Abandon.")
        return charges

    i = 2
    while True:
        suite = input("Ajouter une nouvelle charge ? (o/n) : ").strip().lower()
        if suite != 'o':
            break
        d = demander_float("  Distance depuis la fin de la charge précédente (m) : ")
        pos_courante += d
        type_charge = input(f"Type de la charge {i} (r = répartie, p = ponctuelle) : ").strip().lower()
        if type_charge == 'r':
            longueur = demander_float("  Longueur de la charge répartie (m) : ")
            intensite = demander_float("  Intensité (kN/m) : ")
            charges.append({'type': 'r', 'pos_debut': pos_courante, 'pos_fin': pos_courante + longueur, 'intensite': intensite})
            pos_courante += longueur
        elif type_charge == 'p':
            intensite = demander_float("  Intensité de la charge ponctuelle (kN) : ")
            charges.append({'type': 'p', 'pos_debut': pos_courante, 'pos_fin': pos_courante, 'intensite': intensite})
        else:
            print("Type inconnu, charge ignorée.")
            continue
        i += 1
    return charges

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

def enveloppe_mixte_charges( demi_droites, longueur_structure,charges_base, mode="max", pas=0.01):
    pos_rel_ponct = []
    intensites_ponct = []
    pos_rel_rep = []
    longueurs_rep = []
    intensites_rep = []

    # Séparation des deux types de charges
    for ch in charges_base:
        if ch['type'] == 'p':
            pos_rel_ponct.append(ch['pos_debut'])
            intensites_ponct.append(ch['intensite'])
        elif ch['type'] == 'r':
            pos_rel_rep.append(ch['pos_debut'])
            longueurs_rep.append(ch['pos_fin'] - ch['pos_debut'])
            intensites_rep.append(ch['intensite'])

    # Taille max du train
    fin_train = 0
    if pos_rel_ponct:
        fin_train = max(fin_train, max(pos_rel_ponct))
    if pos_rel_rep:
        fin_train = max(fin_train, max([pos_rel_rep[i] + longueurs_rep[i] for i in range(len(pos_rel_rep))]))
    x_debut = -fin_train
    x_fin = longueur_structure
    x_trains = np.arange(x_debut, x_fin + pas/2, pas)
    extremum_effort = None
    configs_extremes = []

    for x_train in x_trains:
        # Charges ponctuelles (cas spéciaux/discontinuités)
        li_ponct = []
        positions_ponct = []
        for i in range(len(pos_rel_ponct)):
            xi = x_train + pos_rel_ponct[i]
            positions_ponct.append(xi)
            if 0 <= xi <= longueur_structure:
                vals = valeurs_LI_speciaux(demi_droites, xi)
                li_ponct.append([v * intensites_ponct[i] for v in vals])
            else:
                li_ponct.append([0])

        # Charges réparties
        li_repart = []
        positions_repart = []
        for j in range(len(pos_rel_rep)):
            a = x_train + pos_rel_rep[j]
            b = a + longueurs_rep[j]
            positions_repart.append((a, b))
            a_clip = max(0, a)
            b_clip = min(longueur_structure, b)
            if a_clip >= b_clip:
                val = 0
            else:
                val = intensites_rep[j] * integrale_LI_analytique_totale(demi_droites, a_clip, b_clip)
            li_repart.append(val)

        # Toutes les combinaisons ponctuelles
        for comb in product(*li_ponct):
            effort_total = sum(comb) + sum(li_repart)
            if mode == "max":
                better = extremum_effort is None or effort_total > extremum_effort
            else:
                better = extremum_effort is None or effort_total < extremum_effort
            if better:
                extremum_effort = effort_total
                configs_extremes = [{
                    "x_train": x_train,
                    "positions_ponct": positions_ponct,
                    "positions_repart": positions_repart,
                    "effort_ponct": list(comb),
                    "effort_repart": list(li_repart)
                }]
            elif effort_total == extremum_effort:
                configs_extremes.append({
                    "x_train": x_train,
                    "positions_ponct": positions_ponct,
                    "positions_repart": positions_repart,
                    "effort_ponct": list(comb),
                    "effort_repart": list(li_repart)
                })
    return extremum_effort, configs_extremes

def afficher_config_tranchant(config, charges_base):
    idx_p = 0
    idx_r = 0
    for ch in charges_base:
        if ch['type'] == 'p':
            print(f"  Ponctuelle : x = {config['positions_ponct'][idx_p]:.2f} m, Intensité = {ch['intensite']:.2f} kN, Effort : {config['effort_ponct'][idx_p]:.2f}")
            idx_p += 1
        elif ch['type'] == 'r':
            a, b = config['positions_repart'][idx_r]
            print(f"  Répartie   : [{a:.2f} m ; {b:.2f} m], Intensité = {ch['intensite']:.2f} kN/m, Effort : {config['effort_repart'][idx_r]:.2f}")
            idx_r += 1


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
        
        rep = input("Veux-tu faire le calcul pour une combinaison de charges (ponctuelles/réparties) à CETTE section ? (o/n) : ").strip().lower()
        if rep == 'o':
            charges_base = saisir_charges_mix()
            longueur_structure = max(p.abscisse_arrivee for p in poutres)
            tmax, configs_max = enveloppe_mixte_charges(
                demi_droites, longueur_structure, charges_base, mode="max", pas=0.01)
            tmin, configs_min = enveloppe_mixte_charges(
                demi_droites, longueur_structure, charges_base, mode="min", pas=0.01)

            print(f"\n=== Résultats pour la section {abscisse_section:.2f} ===")
            print(f"Effort tranchant maximum : {tmax:.2f}")
            if configs_max:
                print("Configuration charges (max) :")
                afficher_config_tranchant(configs_max[0], charges_base)
            print(f"Effort tranchant minimum : {tmin:.2f}")
            if configs_min:
                print("Configuration charges (min) :")
                afficher_config_tranchant(configs_min[0], charges_base)
            else:
                print("Aucun calcul d'enveloppe effectué pour cette section.")

        rep = input("\nVoulez-vous refaire une coupe sur une AUTRE section ? (o/n) : ").strip().lower()
        if rep != "o":
            break
                
if __name__ == "__main__":
    main()
