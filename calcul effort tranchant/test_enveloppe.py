from structure_de_base_ef import Poutre, Appui
from enveloppe_effort_tranchant import calcul_enveloppe_tranchant_globale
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

# ===== Saisie utilisateur =====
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

# ===== Calcul de l’enveloppe et tracé =====
xs, env_max, env_min = calcul_enveloppe_tranchant_globale(poutres, n_sections=20)

plt.plot(xs, env_max, label="Enveloppe max")
plt.plot(xs, env_min, label="Enveloppe min")
plt.xlabel("x [m]")
plt.ylabel("Effort tranchant extrême")
plt.title("Enveloppe de l'effort tranchant")
plt.legend()
plt.grid(True)
plt.show()
