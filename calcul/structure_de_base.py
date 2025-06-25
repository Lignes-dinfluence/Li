class Appui:
    def __init__(self, type_appui, position):
        self.type_appui = type_appui
        self.position = position

class Poutre:
    def __init__(self, abscisse_depart, abscisse_arrivee, appuis):
        self.abscisse_depart = abscisse_depart
        self.abscisse_arrivee = abscisse_arrivee
        self.longueur = abscisse_arrivee - abscisse_depart
        self.appuis = appuis
        self.liaison_gauche = 1
        self.liaison_droite = 1
        self.deplacement = 1  # Initialisé à 1, jamais demandé à l'utilisateur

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
        for appui in self.appuis:
            print(f" - Type: {appui.type_appui}, Position: {appui.position}")
        print(f"Liaison gauche: {self.liaison_gauche}")
        print(f"Liaison droite: {self.liaison_droite}")
        print(f"Déplacement: {self.deplacement}")

# Exemple d'utilisation
appuis1 = [Appui("simple", 0)]
poutre1 = Poutre(0, 5, appuis1)

# Changement possible par le développeur UNIQUEMENT
poutre1.set_deplacement(0)

poutre1.afficher_infos()
