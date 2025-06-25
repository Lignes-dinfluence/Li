def verification_poutres_gauche(poutres, index_poutre_etudiee):
    """
    poutres : liste de toutes les poutres après découpe
    index_poutre_etudiee : indice de la poutre de gauche (celle juste avant la section)
    """
    poutre_etudiee = poutres[index_poutre_etudiee]

    # 1. Première condition
    if poutre_etudiee.deplacement == 0 or poutre_etudiee.liaison_gauche == 0:
        # On bloque tous les déplacements à gauche (avant cette poutre)
        for i in range(index_poutre_etudiee - 1, -1, -1):
            poutres[i].deplacement = 0

    # 2. Sinon, on teste les combinaisons de liaisons
    elif (poutre_etudiee.liaison_gauche == 1 and poutre_etudiee.liaison_droite == 0) or \
         (poutre_etudiee.liaison_gauche == 1 and poutre_etudiee.liaison_droite == 1):

        # On parcourt vers la gauche à partir de la première poutre reliée à la poutre étudiée
        for i in range(index_poutre_etudiee - 1, -1, -1):
            if poutres[i].liaison_gauche == 0:
                # Si on trouve une coupure, on bloque tout le reste vers la gauche
                for j in range(i, -1, -1):
                    poutres[j].deplacement = 0
                break  # On peut arrêter ici car tout avant sera aussi bloqué
def verification_poutres_droite(poutres, index_poutre_etudiee):
    """
    poutres : liste de toutes les poutres après découpe
    index_poutre_etudiee : indice de la poutre de droite (celle juste après la section)
    """
    poutre_etudiee = poutres[index_poutre_etudiee]

    # 1. Première condition
    if poutre_etudiee.deplacement == 0 or poutre_etudiee.liaison_droite == 0:
        # On bloque tous les déplacements à droite (après cette poutre)
        for i in range(index_poutre_etudiee + 1, len(poutres)):
            poutres[i].deplacement = 0

    # 2. Sinon, on teste les combinaisons de liaisons
    elif (poutre_etudiee.liaison_gauche == 0 and poutre_etudiee.liaison_droite == 1) or \
         (poutre_etudiee.liaison_gauche == 1 and poutre_etudiee.liaison_droite == 1):

        # On parcourt vers la droite à partir de la première poutre reliée à la poutre étudiée
        for i in range(index_poutre_etudiee + 1, len(poutres)):
            if poutres[i].liaison_droite == 0:
                # Si on trouve une coupure, on bloque tout le reste vers la droite
                for j in range(i, len(poutres)):
                    poutres[j].deplacement = 0
                break  # On peut arrêter ici car tout après sera aussi bloqué
