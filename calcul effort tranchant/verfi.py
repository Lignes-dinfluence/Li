def verifier_et_synchroniser_tranchant(poutres, abscisse_section):
    """
    Double passage avec synchronisation, sauf entre les deux poutres de la coupe.
    Les indices de la coupe sont déterminés ici.
    """
    n = len(poutres)
    index_gauche = None
    index_droite = None

    # Détermination des indices de la coupe
    for i, poutre in enumerate(poutres):
        if poutre.abscisse_depart < abscisse_section < poutre.abscisse_arrivee:
            index_gauche = i
            index_droite = i + 1 if i + 1 < n else None
            break

    if index_gauche is None and index_droite is None:
        for i, poutre in enumerate(poutres):
            if abs(poutre.abscisse_depart - abscisse_section) < 1e-9:
                index_gauche = None
                index_droite = i
                break
            if abs(poutre.abscisse_arrivee - abscisse_section) < 1e-9 and i < n - 1:
                index_gauche = i
                index_droite = i + 1
                break
            if abs(poutre.abscisse_arrivee - abscisse_section) < 1e-9 and i == n - 1:
                index_gauche = i
                index_droite = None
                break

    # ... (le reste de la logique de synchronisation)
    # Et tu utilises index_gauche, index_droite exactement comme dans le code donné précédemment

    # Passage de gauche à droite (déjà existant)
    for i, poutre in enumerate(poutres):
        types_appuis = [a.type_appui for a in poutre.appuis]
        
        # Même condition que le moment
        condition = (
            "encastrement" in types_appuis or
            len(set(types_appuis)) >= 2 or
            types_appuis.count("simple") >= 2 or
            ((poutre.liaison_gauche == 0 or poutre.liaison_droite == 0) and len(poutre.appuis) > 0)
        ) 
        condition_deux_liaisons_0 = (
            poutre.liaison_gauche == 0 and poutre.liaison_droite == 0
        )

        if condition:
            poutre.liaison_gauche = 0
            poutre.liaison_droite = 0
            poutre.deplacement = 0
            # Double vérification (poutre précédente et suivante)
            if i > 0 and not (i == index_droite and index_gauche is not None):
                poutre_avant = poutres[i - 1]
                if poutre.liaison_gauche != poutre_avant.liaison_droite:
                    poutre.liaison_gauche = 0
                    poutre_avant.liaison_droite = 0
                    
            if i < len(poutres) - 1 and not (i == index_gauche and index_droite is not None):
                poutre_apres = poutres[i + 1]
                if poutre.liaison_droite != poutre_apres.liaison_gauche:
                    poutre.liaison_droite = 0
                    poutre_apres.liaison_gauche = 0

        elif condition_deux_liaisons_0:
            poutre.deplacement = 0
            if i > 0 and not (i == index_droite and index_gauche is not None):
                poutre_avant = poutres[i - 1]
                if poutre.liaison_gauche != poutre_avant.liaison_droite:
                    poutre.liaison_gauche = 0
                    poutre_avant.liaison_droite = 0
                    
            if i < len(poutres) - 1 and not (i == index_gauche and index_droite is not None):
                poutre_apres = poutres[i + 1]
                if poutre.liaison_droite != poutre_apres.liaison_gauche:
                    poutre.liaison_droite = 0
                    poutre_apres.liaison_gauche = 0

    # Passage de droite à gauche
    for i in reversed(range(len(poutres))):
        poutre = poutres[i]
        types_appuis = [a.type_appui for a in poutre.appuis]

        condition = (
            "encastrement" in types_appuis or
            len(set(types_appuis)) >= 2 or
            types_appuis.count("simple") >= 2 or
            ((poutre.liaison_gauche == 0 or poutre.liaison_droite == 0) and len(poutre.appuis) > 0)
        )
        condition_deux_liaisons_0 = (
            poutre.liaison_gauche == 0 and poutre.liaison_droite == 0
        )

        if condition:
            poutre.liaison_gauche = 0
            poutre.liaison_droite = 0
            poutre.deplacement = 0
            # Double vérification (poutre suivante et précédente)
            if i > 0 and not (i == index_droite and index_gauche is not None):
                poutre_avant = poutres[i - 1]
                if poutre.liaison_gauche != poutre_avant.liaison_droite:
                    poutre.liaison_gauche = 0
                    poutre_avant.liaison_droite = 0
            if i < len(poutres) - 1 and not (i == index_gauche and index_droite is not None):
                poutre_apres = poutres[i + 1]
                if poutre.liaison_droite != poutre_apres.liaison_gauche:
                    poutre.liaison_droite = 0
                    poutre_apres.liaison_gauche = 0

        elif condition_deux_liaisons_0:
            poutre.deplacement = 0
            if i > 0 and not (i == index_droite and index_gauche is not None):
                poutre_avant = poutres[i - 1]
                if poutre.liaison_gauche != poutre_avant.liaison_droite:
                    poutre.liaison_gauche = 0
                    poutre_avant.liaison_droite = 0
            if i < len(poutres) - 1 and not (i == index_gauche and index_droite is not None):
                poutre_apres = poutres[i + 1]
                if poutre.liaison_droite != poutre_apres.liaison_gauche:
                    poutre.liaison_droite = 0
                    poutre_apres.liaison_gauche = 0
    return index_gauche, index_droite

