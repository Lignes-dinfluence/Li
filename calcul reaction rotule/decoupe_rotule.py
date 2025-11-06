from structure_de_base_rotule import Poutre

def decouper_poutres_rotule(poutres, abscisse_de_la_section, appui_sur_section=None):
    nouvelles_poutres = []
    n = len(poutres)
    i = 0
    while i < n:
        # Découpe à la jonction interne (fin d'une, début de la suivante)
        if i < n - 1 and abs(poutres[i].abscisse_arrivee - abscisse_de_la_section) < 1e-9 and abs(poutres[i+1].abscisse_depart - abscisse_de_la_section) < 1e-9:
            poutre_gauche = poutres[i]
            poutre_droite = poutres[i+1]
            # On regarde s'il y a un appui à la section sur l'un ou l'autre corps
            appui_gauche = [a for a in poutre_gauche.appuis if abs(a.position - abscisse_de_la_section) < 1e-9]
            appui_droite = [a for a in poutre_droite.appuis if abs(a.position - abscisse_de_la_section) < 1e-9]
            autres_appuis_gauche = [a for a in poutre_gauche.appuis if abs(a.position - abscisse_de_la_section) > 1e-9]
            autres_appuis_droite = [a for a in poutre_droite.appuis if abs(a.position - abscisse_de_la_section) > 1e-9]

            # Cas où il y a un appui sur la section
            if appui_gauche or appui_droite:
                # On suppose qu'il ne peut y avoir qu'un seul appui à la section (sinon, tu adaptes)
                appui_section = (appui_gauche + appui_droite)[0]

                if appui_sur_section == "g":
                    # Il veut la réaction à gauche
                    # Si l'appui est dans le corps gauche, on le transfère à droite
                    if appui_section in appui_gauche:
                        appuis_gauche_final = autres_appuis_gauche
                        appuis_droite_final = autres_appuis_droite + [appui_section]
                    else:
                        appuis_gauche_final = autres_appuis_gauche
                        appuis_droite_final = autres_appuis_droite + appui_droite  # il était déjà à droite
                elif appui_sur_section == "d":
                    # Il veut la réaction à droite
                    # Si l'appui est dans le corps droit, on le transfère à gauche
                    if appui_section in appui_droite:
                        appuis_gauche_final = autres_appuis_gauche + [appui_section]
                        appuis_droite_final = autres_appuis_droite
                    else:
                        appuis_gauche_final = autres_appuis_gauche + appui_gauche  # il était déjà à gauche
                        appuis_droite_final = autres_appuis_droite
                else:
                    raise ValueError("Le choix 'g' ou 'd' est obligatoire pour la découpe sur appui.")
            else:
                # Pas d'appui à la section, découpe normale
                appuis_gauche_final = poutre_gauche.appuis
                appuis_droite_final = poutre_droite.appuis

            # Création des nouvelles poutres découpées
            poutre_g = Poutre(poutre_gauche.abscisse_depart, abscisse_de_la_section, appuis_gauche_final)
            poutre_d = Poutre(abscisse_de_la_section, poutre_droite.abscisse_arrivee, appuis_droite_final)
            poutre_g.liaison_gauche = poutre_gauche.liaison_gauche
            poutre_g.liaison_droite = 1
            poutre_g.deplacement = 1
            poutre_d.liaison_gauche = 1
            poutre_d.liaison_droite = poutre_droite.liaison_droite
            poutre_d.deplacement = 1

            nouvelles_poutres.append(poutre_g)
            nouvelles_poutres.append(poutre_d)
            i += 2  # On saute la poutre suivante (déjà découpée)
        else:
            nouvelles_poutres.append(poutres[i])
            i += 1

    return nouvelles_poutres
