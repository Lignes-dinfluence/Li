from .structure_de_base import Poutre

def decouper_poutres(poutres, abscisse_de_la_section):
    """
    Découpe la structure selon l’abscisse donnée, avec gestion spéciale des appuis.
    - Si section sur extrémité : à définir plus tard
    - Si section sur un appui : découpe + liaisons coupées (0) + appui supprimé
    - Sinon découpe classique
    """
    nouvelles_poutres = []
    decoupe_faite = False

    for poutre in poutres:
        # Section sur l'extrémité
        if (abscisse_de_la_section == poutre.abscisse_depart or abscisse_de_la_section == poutre.abscisse_arrivee) and not decoupe_faite:
            # À définir plus tard : pour l'instant, on laisse la poutre inchangée
            nouvelles_poutres.append(poutre)
            decoupe_faite = True

        # Section sur un appui
        elif any(a['x'] == abscisse_de_la_section for a in poutre.appuis) and not decoupe_faite:
            # On enlève l’appui situé à abscisse_de_la_section
            appuis_restants = [a for a in poutre.appuis if a['x'] != abscisse_de_la_section]
            # On découpe
            poutre_gauche = Poutre(
                poutre.abscisse_depart,
                abscisse_de_la_section,
                [a for a in appuis_restants if a['x'] < abscisse_de_la_section]
            )
            poutre_droite = Poutre(
                abscisse_de_la_section,
                poutre.abscisse_arrivee,
                [a for a in appuis_restants if a['x'] > abscisse_de_la_section]
            )
            # Copie des liaisons/déplacement
            poutre_gauche.liaison_gauche = poutre.liaison_gauche
            poutre_gauche.liaison_droite = 0  # LIAISON DROITE À 0
            poutre_gauche.deplacement = poutre.deplacement

            poutre_droite.liaison_gauche = 0  # LIAISON GAUCHE À 0
            poutre_droite.liaison_droite = poutre.liaison_droite
            poutre_droite.deplacement = poutre.deplacement

            nouvelles_poutres.extend([poutre_gauche, poutre_droite])
            decoupe_faite = True

        # Découpe classique
        elif (poutre.abscisse_depart < abscisse_de_la_section < poutre.abscisse_arrivee) and not decoupe_faite:
            appuis_gauche = [a for a in poutre.appuis if a['x'] < abscisse_de_la_section]
            appuis_droite = [a for a in poutre.appuis if a['x'] > abscisse_de_la_section]
            poutre_gauche = Poutre(
                poutre.abscisse_depart,
                abscisse_de_la_section,
                appuis_gauche
            )
            poutre_gauche.liaison_gauche = poutre.liaison_gauche
            poutre_gauche.liaison_droite = poutre.liaison_droite
            poutre_gauche.deplacement = poutre.deplacement

            poutre_droite = Poutre(
                abscisse_de_la_section,
                poutre.abscisse_arrivee,
                appuis_droite
            )
            poutre_droite.liaison_gauche = poutre.liaison_gauche
            poutre_droite.liaison_droite = poutre.liaison_droite
            poutre_droite.deplacement = poutre.deplacement

            nouvelles_poutres.extend([poutre_gauche, poutre_droite])
            decoupe_faite = True

        else:
            nouvelles_poutres.append(poutre)
    return nouvelles_poutres
