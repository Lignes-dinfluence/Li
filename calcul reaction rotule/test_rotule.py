from copy import deepcopy
from structure_de_base_rotule import Poutre, Appui
from decoupe_rotule import decouper_poutres_rotule
from verification_rotule import verifier_et_synchroniser_rotule
from demi_droite_rotule import traiter_demi_droites_apres_decoupe
import matplotlib.pyplot as plt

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


def tracer_segments_rotule(segments, poutres, abscisse_section=None, titre="Ligne d'influence (rotule)"):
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
    plt.ylabel("Ligne d'influence")
    plt.title(titre)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()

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
        # ------- CONTROLE DE SAISIE DE LA SECTION -------
        while True:
            abscisse_section = demander_float("\nÀ quelle abscisse (rotule) veux-tu découper la structure ? ")
            # Vérifie si c'est bien une jonction interne (fin d'une poutre = début de la suivante)
            index_gauche = None
            index_droite = None
            for i in range(len(poutres_base) - 1):
                if abs(poutres_base[i].abscisse_arrivee - abscisse_section) < 1e-9 and abs(poutres_base[i + 1].abscisse_depart - abscisse_section) < 1e-9:
                    index_gauche = i
                    index_droite = i + 1
                    break

            if index_gauche is None or index_droite is None:
                print("❌ Erreur : La section doit être à la jonction INTERNE de deux poutres (fin d'une, début de l'autre).")
                print("→ Recommence avec une abscisse correspondant à la fin d'une poutre ET au début de la suivante.")
                continue
            else:
                break

        # --------- Gestion de l'appui sur la section ---------
        appui_sur_section = None
        section_est_sur_appui = False
        for poutre in [poutres_base[index_gauche], poutres_base[index_droite]]:
            for appui in poutre.appuis:
                if abs(appui.position - abscisse_section) < 1e-9:
                    section_est_sur_appui = True
                    break
            if section_est_sur_appui:
                break

        if section_est_sur_appui:
            while True:
                choix = input("Appui sur la rotule ! Ligne d'influence à GAUCHE (g) ou DROITE (d) de l'appui ? [g/d] : ").strip().lower()
                if choix in ("g", "d"):
                    appui_sur_section = choix
                    break
                else:
                    print("Réponse non reconnue. Veuillez saisir 'g' ou 'd'.")

        # ---------------- DÉCOUPE ----------------
        poutres_decoupees = decouper_poutres_rotule(
    deepcopy(poutres_base), abscisse_section, appui_sur_section

        )

        print("\n=== Résumé des poutres APRÈS découpe ===")
        for i, poutre in enumerate(poutres_decoupees):
            print(f"\n--- Poutre {i+1} ---")
            poutre.afficher_infos()

        # ---------------- SYNCHRONISATION ----------------
        index_gauche, index_droite = verifier_et_synchroniser_rotule(poutres_decoupees, abscisse_section)

        print("\n=== Résumé des poutres APRÈS synchronisation ===")
        for i, poutre in enumerate(poutres_decoupees):
            print(f"\n--- Poutre {i+1} ---")
            poutre.afficher_infos()

        # ==== Calcul automatique des équations de demi-droites (rotule) ====
        demi_droites = traiter_demi_droites_apres_decoupe(
            poutres_decoupees, abscisse_section, index_gauche, index_droite
        )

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

        tracer_segments_rotule(segments=demi_droites, poutres=poutres_decoupees, abscisse_section=abscisse_section)

        rep = input("\nVoulez-vous refaire une coupe sur une AUTRE section ? (o/n) : ").strip().lower()
        if rep != "o":
            break

if __name__ == "__main__":
    main()
