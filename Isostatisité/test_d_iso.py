class Appui:
    def __init__(self, type_appui, position):
        self.type_appui = type_appui  # "simple", "double", "encastrement"
        self.position = position      # abscisse de l'appui (float)

    def __repr__(self):
        return f"Appui(type='{self.type_appui}', position={self.position})"

class Poutre:
    def __init__(self, abscisse_depart, abscisse_arrivee, appuis=None):
        self.abscisse_depart = abscisse_depart    # float
        self.abscisse_arrivee = abscisse_arrivee  # float
        self.longueur = abscisse_arrivee - abscisse_depart
        self.appuis = appuis if appuis is not None else []  # liste d'objets Appui

        # Liaisons aux extrémités (0 = rotule ouverte, 1 = liaison)
        self.liaison_gauche = 1
        self.liaison_droite = 1
        self.deplacement = 1  # 1 = mobile, 0 = bloquée

    def set_liaison_gauche(self, val):
        if val in (0, 1):
            self.liaison_gauche = val
        else:
            raise ValueError("Liaison gauche doit être 0 ou 1 uniquement.")

    def set_liaison_droite(self, val):
        if val in (0, 1):
            self.liaison_droite = val
        else:
            raise ValueError("Liaison droite doit être 0 ou 1 uniquement.")

    def set_deplacement(self, val):
        if val in (0, 1):
            self.deplacement = val
        else:
            raise ValueError("Déplacement doit être 0 ou 1 uniquement.")

    def afficher_infos(self):
        print(f"Poutre de longueur {self.longueur} m")
        print(f"Abscisse de départ : {self.abscisse_depart}")
        print(f"Abscisse d'arrivée : {self.abscisse_arrivee}")
        print("Appuis:")
        if not self.appuis:
            print("  (Aucun)")
        for appui in self.appuis:
            print(f" - Type: {appui.type_appui}, Position: {appui.position}")
        print(f"Liaison gauche: {self.liaison_gauche}")
        print(f"Liaison droite: {self.liaison_droite}")
        print(f"Déplacement: {self.deplacement}")

    def __repr__(self):
        return (f"Poutre({self.abscisse_depart}, {self.abscisse_arrivee}, "
                f"appuis={self.appuis}, liaison_gauche={self.liaison_gauche}, "
                f"liaison_droite={self.liaison_droite}, deplacement={self.deplacement})")
        
def condition_equilibre_globale(poutres):
    N_poutres = len(poutres)
    N_simple = 0
    N_double = 0
    N_encastrement = 0

    for poutre in poutres:
        for appui in poutre.appuis:
            if appui.type_appui == "simple":
                N_simple += 1
            elif appui.type_appui == "double":
                N_double += 1
            elif appui.type_appui == "encastrement":
                N_encastrement += 1

    if N_poutres == 1:
        result = (1 * N_simple + 2 * N_double + 3 * N_encastrement) - 3
    else:
        result = 2 * N_poutres - 2  +  (1 * N_simple + 2 * N_double + 3 * N_encastrement) -  3 * N_poutres 
        
    return result


def condition_speciale(poutre):
    # 1. Présence d'un encastrement
    if any(appui.type_appui == "encastrement" for appui in poutre.appuis):
        return True
    # 2. Au moins 2 appuis
    if len(poutre.appuis) >= 2:
        return True
    # 3. lg = 0 et ld = 0
    if poutre.liaison_gauche == 0 and poutre.liaison_droite == 0:
        return True
    # 4. lg = 0 et appui pas à xdebut
    if poutre.liaison_gauche == 0 and any(appui.position != poutre.abscisse_depart for appui in poutre.appuis):
        return True
    # 5. ld = 0 et appui pas à xfin
    if poutre.liaison_droite == 0 and any(appui.position != poutre.abscisse_arrivee for appui in poutre.appuis):
        return True
    return False

def synchroniser_liaisons_deplacement(poutres):
    for i, poutre in enumerate(poutres):
        if condition_speciale(poutre):
            poutre.deplacement = 0
            poutre.liaison_gauche = 0
            poutre.liaison_droite = 0
            # Synchronisation gauche
            if i > 0 and poutre.liaison_gauche != poutres[i-1].liaison_droite:
                poutre.liaison_gauche = 0
                poutres[i-1].liaison_droite = 0
            # Synchronisation droite
            if i < len(poutres)-1 and poutre.liaison_droite != poutres[i+1].liaison_gauche:
                poutre.liaison_droite = 0
                poutres[i+1].liaison_gauche = 0
    # Passage inverse
    for i in reversed(range(len(poutres))):
        poutre = poutres[i]
        if condition_speciale(poutre):
            poutre.deplacement = 0
            poutre.liaison_gauche = 0
            poutre.liaison_droite = 0
            if i > 0 and poutre.liaison_gauche != poutres[i-1].liaison_droite:
                poutre.liaison_gauche = 0
                poutres[i-1].liaison_droite = 0
            if i < len(poutres)-1 and poutre.liaison_droite != poutres[i+1].liaison_gauche:
                poutre.liaison_droite = 0
                poutres[i+1].liaison_gauche = 0

def tous_deplacements_bloques(poutres):
    """Renvoie True si tous les déplacements sont à 0"""
    for poutre in poutres:
        if poutre.deplacement != 0:
            return False
    return True

def au_moins_un_encastrement_ou_double(poutres):
    for poutre in poutres:
        for appui in poutre.appuis:
            if appui.type_appui in ("encastrement", "double"):
                return True
    return False
