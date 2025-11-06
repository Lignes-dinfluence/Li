from structure_de_base_ef import Poutre

def decouper_poutres_tranchant(poutres, abscisse_de_la_section, appui_sur_section=None):
    """
    Découpe la structure pour l'effort tranchant.
    Gère 3 cas :
      1. Section sur un appui (hors extrémité) : découpe spéciale, l'appui va à gauche ou à droite selon le choix de l'utilisateur (obligatoire).
      2. Section sur un appui situé exactement sur une extrémité (début/fin de la poutre) : on enlève simplement l'appui, pas de découpe.
      3. Section à l'intérieur d'une poutre (ni appui, ni extrémité) : découpe classique.
    """
    nouvelles_poutres = []

    for poutre in poutres:
        # Détection des cas
        section_sur_appui = any(abs(a.position - abscisse_de_la_section) < 1e-9 for a in poutre.appuis)
        sur_extremite = abs(poutre.abscisse_depart - abscisse_de_la_section) < 1e-9 or abs(poutre.abscisse_arrivee - abscisse_de_la_section) < 1e-9

        # --- Cas 1 : Section sur un appui (hors extrémité) ---
        if section_sur_appui and not sur_extremite:
            if appui_sur_section not in ("g", "d"):
                raise ValueError("Le choix 'g' (gauche) ou 'd' (droite) est obligatoire pour la découpe sur appui (hors extrémité).")
            appui_section = [a for a in poutre.appuis if abs(a.position - abscisse_de_la_section) < 1e-9][0]
            autres_appuis = [a for a in poutre.appuis if abs(a.position - abscisse_de_la_section) > 1e-9]
            if appui_sur_section == "d":  # Effort tranchant à droite de l'appui → l'appui reste à gauche
                appuis_gauche = autres_appuis + [appui_section]
                appuis_droite = autres_appuis
                # Appui sur la coupe reste sur la poutre de gauche (<=)
                poutre_gauche = Poutre(
                    poutre.abscisse_depart, abscisse_de_la_section,
                    [a for a in appuis_gauche if a.position <= abscisse_de_la_section]
                )
                poutre_droite = Poutre(
                    abscisse_de_la_section, poutre.abscisse_arrivee,
                    [a for a in appuis_droite if a.position > abscisse_de_la_section]
                )
            elif appui_sur_section == "g":  # Effort tranchant à gauche de l'appui → l'appui va à droite
                appuis_gauche = autres_appuis
                appuis_droite = autres_appuis + [appui_section]
                # Appui sur la coupe reste sur la poutre de droite (>=)
                poutre_gauche = Poutre(
                    poutre.abscisse_depart, abscisse_de_la_section,
                    [a for a in appuis_gauche if a.position < abscisse_de_la_section]
                )
                poutre_droite = Poutre(
                    abscisse_de_la_section, poutre.abscisse_arrivee,
                    [a for a in appuis_droite if a.position >= abscisse_de_la_section]
                )
            # Attributs des poutres
            poutre_gauche.liaison_gauche = poutre.liaison_gauche
            poutre_gauche.liaison_droite = 1
            poutre_gauche.deplacement = 1
            poutre_droite.liaison_gauche = 1
            poutre_droite.liaison_droite = poutre.liaison_droite
            poutre_droite.deplacement = 1
            nouvelles_poutres.extend([poutre_gauche, poutre_droite])

        # --- Cas 2 : Section sur un appui situé sur une extrémité ---
        elif section_sur_appui and sur_extremite:
            # On enlève simplement l'appui à la section
            poutre.appuis = [a for a in poutre.appuis if abs(a.position - abscisse_de_la_section) > 1e-9]
            nouvelles_poutres.append(poutre)

        # --- Cas 3 : Découpe classique (section à l'intérieur, pas sur appui ni extrémité) ---
        elif poutre.abscisse_depart < abscisse_de_la_section < poutre.abscisse_arrivee:
            appuis_gauche = [a for a in poutre.appuis if a.position < abscisse_de_la_section]
            appuis_droite = [a for a in poutre.appuis if a.position > abscisse_de_la_section]
            poutre_gauche = Poutre(
                poutre.abscisse_depart, abscisse_de_la_section, appuis_gauche)
            poutre_droite = Poutre(
                abscisse_de_la_section, poutre.abscisse_arrivee, appuis_droite)
            poutre_gauche.liaison_gauche = poutre.liaison_gauche
            poutre_gauche.liaison_droite = poutre.liaison_droite
            poutre_gauche.deplacement = 1
            poutre_droite.liaison_gauche = poutre.liaison_gauche
            poutre_droite.liaison_droite = poutre.liaison_droite
            poutre_droite.deplacement = 1
            nouvelles_poutres.extend([poutre_gauche, poutre_droite])

        # --- Autres cas : la poutre n'est pas concernée par la coupe ---
        else:
            nouvelles_poutres.append(poutre)

    return nouvelles_poutres
