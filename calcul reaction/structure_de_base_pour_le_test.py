# tout le code qui suit est la meme chose pour le calcul du moment, reaction et effort tranchant
# de ce fait on se propose de le mettre dans le fichier principale une fois qu'on fini tout le test
# C'est le premier code
class Appui:  #classe representant un appui sur une poutre.
    def __init__(self, type_appui, position):
        self.type_appui = type_appui  # "simple", "double", "encastrement"
        self.position = position      # abscisse de l'appui (float)

    def __repr__(self):
        return f"Appui(type='{self.type_appui}', position={self.position})"

class Poutre: #classe representant une poutre isostatique.
    def __init__(self, abscisse_depart, abscisse_arrivee, appuis=None):
        self.abscisse_depart = abscisse_depart    # float
        self.abscisse_arrivee = abscisse_arrivee  # float
        self.longueur = abscisse_arrivee - abscisse_depart
        self.appuis = appuis if appuis is not None else []  # liste d'objets Appui

        # Liaisons aux extrémités (0 = liaison bloqué , 1 = liaison mobile), elles sont initialisé par 1 et ne peut pas prendre que 0 ou 1
        # selon certaines condition
        self.liaison_gauche = 1
        self.liaison_droite = 1
        self.deplacement = 1  # 1 = mobile, 0 = bloquée; Le deplacement permet juste de savoir si la poutre va bouger ou pas 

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
        #Affiche un resumé detaillé des poutres avec la longueur, xdebut, xfin, liaison gauche, liaison droite et le deplacement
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
