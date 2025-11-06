from test_d_iso import Appui, Poutre
from test_d_iso import synchroniser_liaisons_deplacement
from test_d_iso import condition_equilibre_globale
from test_d_iso import au_moins_un_encastrement_ou_double
from test_d_iso import tous_deplacements_bloques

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

def saisie_poutres():
    poutres = []
    nb_poutres = demander_int("Combien de poutres à créer ? ")
    for i in range(nb_poutres):
        print(f"\n=== Poutre {i+1} ===")
        x0 = demander_float("  Abscisse de départ : ")
        x1 = demander_float("  Abscisse d'arrivée : ")
        appuis = saisir_appuis()
        poutre = Poutre(x0, x1, appuis)
        poutres.append(poutre)
    return poutres

if __name__ == "__main__":
    print("\n========= SAISIE DE LA STRUCTURE =========\n")
    poutres = saisie_poutres()
    print("\nRésumé de la structure :\n")
    for i, poutre in enumerate(poutres):
        print(f"--- Poutre {i+1} ---")
        poutre.afficher_infos()

# --- 1. Vérification globale d’équilibre ---
equilibre = condition_equilibre_globale(poutres)
print(f"Résultat du test d’équilibre l + r - 3*c = {equilibre}")
if equilibre == 0:
    print("maintenant nous allons verifier la disposition des appuis\n")
elif equilibre < 0:
    print("La structure est un mécanisme (trop peu d’appuis ou de liaisons).")
    exit()
else:
    print("La structure est hyperstatique (trop d’appuis ou de liaisons).")
    exit()

# --- 2. Synchronisation des liaisons/déplacements ---
synchroniser_liaisons_deplacement(poutres)

# --- 3. Vérification : tous les déplacements doivent être bloqués ---
if not tous_deplacements_bloques(poutres):
    print("Mauvaise disposition des appuis")
    exit()

# --- 4. Vérification finale : au moins un appui double ou encastrement ---
if not au_moins_un_encastrement_ou_double(poutres):
    print("Erreur : Il n'y a ni appui double, ni encastrement dans la structure pour bloquer le deplacement horizontale.Vérifiez la disposition des appuis.")
    exit()

# --- 5. Affichage final (structure validée) ---

print("\n l + r = 3c et une bonne disposition des appuis\n")
print("Vous pouvez continuer les calculs.\n")


