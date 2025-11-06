from structure_de_base_ef import Poutre, Appui
from decoupe_provi import decouper_poutres_tranchant
from verfi import verifier_et_synchroniser_tranchant
from demi_droite_prvi import traiter_demi_droites_apres_decoupe
import matplotlib.pyplot as plt

# 1. Structure d'essai (adapte si besoin)
poutre = Poutre(0, 10, [Appui('simple', 0), Appui('simple', 5)])
poutres = [poutre]

# 2. Discrétisation des sections où l’on veut l’enveloppe
n_sections = 20
x_start = min(p.abscisse_depart for p in poutres)
x_end   = max(p.abscisse_arrivee for p in poutres)
xs = [x_start + i*(x_end-x_start)/(n_sections-1) for i in range(n_sections)]

enveloppe_max = []
enveloppe_min = []

for x_section in xs:
    # a. Découper la structure à x_section (pas d'appui sur section ici)
    poutres_decoupees = decouper_poutres_tranchant([Poutre(p.abscisse_depart, p.abscisse_arrivee, list(p.appuis)) for p in poutres], x_section)
    # b. Synchronisation des liaisons
    index_gauche, index_droite = verifier_et_synchroniser_tranchant(poutres_decoupees, x_section)
    # c. Générer les demi-droites pour cette découpe
    demi_droites = traiter_demi_droites_apres_decoupe(
        poutres_decoupees, x_section, index_gauche, index_droite
    )
    # d. Ligne d’influence de V en x_section : valeurs de la L.I. en chaque x_charge (déplacement de la charge)
    # Pour structure 1 segment, la L.I. est donnée par eq sur chaque segment
    # On évalue la L.I. sur n_points le long de la structure (ici, sur la même grille xs)
    LI = [0]*n_sections
    for j, x_charge in enumerate(xs):
        for d in demi_droites:
            if d.x_start - 1e-9 <= x_charge <= d.x_end + 1e-9 and d.eq_known and d.eq is not None:
                LI[j] = d.eq(x_charge)
    # e. Enveloppe en x_section = max et min sur la L.I.
    enveloppe_max.append(max(LI))
    enveloppe_min.append(min(LI))

# 3. Tracé résultat
plt.plot(xs, enveloppe_max, label="Enveloppe max")
plt.plot(xs, enveloppe_min, label="Enveloppe min")
plt.xlabel("x [m]")
plt.ylabel("Effort tranchant extrême")
plt.title("Enveloppe complète de l'effort tranchant")
plt.legend()
plt.grid(True)
plt.show()
