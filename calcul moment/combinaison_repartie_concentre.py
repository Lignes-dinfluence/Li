from copy import deepcopy
from structure_de_base import Poutre, Appui
from decoupe_la_structure_moment import decouper_poutres
from verification_moment import verifier_et_synchroniser_moment
from demi_droite_moment import traiter_demi_droites_apres_decoupe
import matplotlib.pyplot as plt
import numpy as np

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


def effet_total_charges_melangees(demi_droites, charges):
    total = 0.0
    for c in charges:
        if c['type'] == 'p':
            total += get_LI_at_x(demi_droites, c['pos_debut']) * c['intensite']
        elif c['type'] == 'r':
            a, b = c['pos_debut'], c['pos_fin']
            aire = integrale_LI_analytique_totale(demi_droites, a, b)
            total += c['intensite'] * aire

    return total

def enveloppe_train_mixte(demi_droites, charges_base, longueur_structure, pas=0.01):
    if not charges_base:
        return None, [], None, []
    x_rel_gauche = min(c['pos_debut'] for c in charges_base)
    x_rel_droite = max(c['pos_fin'] for c in charges_base)
    x_train_start = -x_rel_droite
    x_train_end   = longueur_structure - x_rel_gauche
    x_trains = np.arange(x_train_start, x_train_end + pas/2, pas)
    moment_max, moment_min = None, None
    config_max, config_min = [], []
    for x_train in x_trains:
        charges_courantes = []
        for c in charges_base:
            c_copy = c.copy()
            if c['type'] == 'p':
                c_copy['pos_debut'] = x_train + c['pos_debut']
            elif c['type'] == 'r':
                c_copy['pos_debut'] = x_train + c['pos_debut']
                c_copy['pos_fin']   = x_train + c['pos_fin']
            charges_courantes.append(c_copy)
        moment = effet_total_charges_melangees(demi_droites, charges_courantes)
        if (moment_max is None) or (moment > moment_max):
            moment_max = moment
            config_max = [charges_courantes]
        elif moment == moment_max:
            config_max.append(charges_courantes)
        if (moment_min is None) or (moment < moment_min):
            moment_min = moment
            config_min = [charges_courantes]
        elif moment == moment_min:
            config_min.append(charges_courantes)
    return moment_max, config_max, moment_min, config_min


def afficher_config(config):
    for c in config:
        if c['type'] == 'p':
            print(f"  Ponctuelle : x = {c['pos_debut']:.2f} m, Intensité = {c['intensite']:.2f} kN")
        elif c['type'] == 'r':
            print(f"  Répartie   : [{c['pos_debut']:.2f} m ; {c['pos_fin']:.2f} m], Intensité = {c['intensite']:.2f} kN/m")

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
        x_end = max(p.abscisse_arrivee for p in poutres)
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

        rep = input("Veux-tu faire le calcul pour une combinaison de charges (ponctuelles/réparties) à CETTE section ? (o/n) : ").strip().lower()
        if rep == 'o':
            charges_base = saisir_charges_mix()
            longueur_structure = max(p.abscisse_arrivee for p in poutres)
            moment_max, configs_max, moment_min, configs_min = enveloppe_train_mixte(
                demi_droites, charges_base, longueur_structure, pas=0.01
            )
            print(f"\n=== Résultats pour la section {abscisse_section:.2f} ===")
            print(f"Moment maximum : {moment_max:.2f}")
            if configs_max:
                print("Configuration charges (max) :")
                afficher_config(configs_max[0])
            print(f"Moment minimum : {moment_min:.2f}")
            if configs_min:
                print("Configuration charges (min) :")
                afficher_config(configs_min[0])
        else:
            print("Aucun calcul d'enveloppe effectué pour cette section.")

        rep_section = input("\nVoulez-vous refaire une coupe sur une AUTRE section ? (o/n) : ").strip().lower()
        if rep_section != "o":
            break

if __name__ == "__main__":
    main()
