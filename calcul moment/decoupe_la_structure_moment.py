#C'est le 2e code
# Il permet de coupe la structure selon la ou on a la section en fonction des cas
# le découpe classique c'est quand on coupe une poutre on aura alors deux poutre ou on va ensuite on reparti les attributs les de part
# et d'autre 
from structure_de_base import Poutre

def decouper_poutres(poutres, abscisse_de_la_section):
    """
    Fonction qui applique les règles suivantes :
      - Si la coupe est à l’extrémité d’une poutre avec un appui simple/double :
          Pas de découpe, on enlève l’appui, on coupe la liaison, déplacement = 0 et liaisons = 0 partout.
      - Si la coupe est à l’extrémité d’une poutre avec un encastrement :
          Pas de découpe, on enlève l’encastrement, on coupe la liaison, (autres liaisons inchangées)
      - Si la coupe est à l’extrémité sans appui :
          Pas de découpe, déplacement = 0 et liaisons = 0 partout.
      - Si la coupe est sur un appui (mais pas sur une extrémité) :
          Découpe à la section, enlève l’appui, coupe la liaison
      - Sinon (coupe à l’intérieur, pas sur appui ni extrémité) :
          Découpe classique
    """

    # On prépare des listes pour détecter les cas globaux (action sur toute la structure)
    simples_doubles = []
    encastrements = []
    rien = []

    # Première boucle : on scanne toutes les poutres pour détecter les cas globaux
    for poutre in poutres:
        section_gauche = abscisse_de_la_section == poutre.abscisse_depart
        section_droite = abscisse_de_la_section == poutre.abscisse_arrivee
        section_extremite = section_gauche or section_droite

        # Liste des appuis sur l'extrémité où on coupe
        appuis_extremite = [a for a in poutre.appuis if
            (section_gauche and a.position == poutre.abscisse_depart) or
            (section_droite and a.position == poutre.abscisse_arrivee)
        ]

        has_simple_double = any(a.type_appui in ("simple", "double") for a in appuis_extremite)
        has_encastrement = any(a.type_appui == "encastrement" for a in appuis_extremite)
        has_appui = len(appuis_extremite) > 0

        if section_extremite and has_simple_double:
            simples_doubles.append(poutre)
        elif section_extremite and has_encastrement:
            encastrements.append(poutre)
        elif section_extremite and not has_appui:
            rien.append(poutre)

    # ----- CAS 1 : extrémité avec appui simple/double -----
    if simples_doubles:
        for p in simples_doubles:
            p.appuis = [a for a in p.appuis if not (
                (a.position == abscisse_de_la_section) and (a.type_appui in ("simple", "double")))]
            # Coupe la liaison à l'extrémité
            if abscisse_de_la_section == p.abscisse_depart:
                p.liaison_gauche = 0
            if abscisse_de_la_section == p.abscisse_arrivee:
                p.liaison_droite = 0
        # On met déplacement = 0 ET liaisons = 0 partout
        for p in poutres:
            p.deplacement = 0
            p.liaison_gauche = 0
            p.liaison_droite = 0
        return poutres

    # ----- CAS 2 : extrémité avec encastrement -----
    if encastrements:
        for p in encastrements:
            p.appuis = [a for a in p.appuis if not (
                (a.position == abscisse_de_la_section) and (a.type_appui == "encastrement"))]
            if abscisse_de_la_section == p.abscisse_depart:
                p.liaison_gauche = 0
            if abscisse_de_la_section == p.abscisse_arrivee:
                p.liaison_droite = 0
        return poutres  
    
    # ----- CAS 3 : extrémité sans appui -----
    if rien:
        for p in poutres:
            p.deplacement = 0
            p.liaison_gauche = 0
            p.liaison_droite = 0
        return poutres

    # ----- CAS LOCAUX : découpe sur appui (hors extrémité), ou découpe classique -----
    nouvelles_poutres = []
    for poutre in poutres:
        # Découpe sur appui (hors extrémité)
        if any(a.position == abscisse_de_la_section for a in poutre.appuis) and not (
            abscisse_de_la_section == poutre.abscisse_depart or abscisse_de_la_section == poutre.abscisse_arrivee):
            appuis_restants = [a for a in poutre.appuis if a.position != abscisse_de_la_section]
            poutre_gauche = Poutre(
                poutre.abscisse_depart, abscisse_de_la_section,
                [a for a in appuis_restants if a.position < abscisse_de_la_section])
            poutre_droite = Poutre(
                abscisse_de_la_section, poutre.abscisse_arrivee,
                [a for a in appuis_restants if a.position > abscisse_de_la_section])
            poutre_gauche.liaison_gauche = poutre.liaison_gauche
            poutre_gauche.liaison_droite = 0
            poutre_gauche.deplacement = 1
            poutre_droite.liaison_gauche = 0
            poutre_droite.liaison_droite = poutre.liaison_droite
            poutre_droite.deplacement = 1
            nouvelles_poutres.extend([poutre_gauche, poutre_droite])

        # Découpe classique (à l'intérieur, pas sur appui ni extrémité)
        elif (poutre.abscisse_depart < abscisse_de_la_section < poutre.abscisse_arrivee):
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

        else:
            # La poutre n'est pas concernée par la coupe, on la garde telle quelle
            nouvelles_poutres.append(poutre)

    return nouvelles_poutres
