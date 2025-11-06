#C'est le 3e code
def verifier_et_synchroniser_reaction(poutres):
    """
    Double passage : de la première à la dernière, puis de la dernière à la première.
    À chaque passage, on applique la logique de double vérification.
    """
    # Passage de gauche à droite (déjà existant)
    for i, poutre in enumerate(poutres):
        types_appuis = [a.type_appui for a in poutre.appuis]
        
        """cette condition verifi si on un encastrement ou deux appuis de types ou bien au moins deux appuis simples ou encore (lg=0 ou ld=0) et un appui
        """ 
        condition = (
            "encastrement" in types_appuis or
            len(set(types_appuis)) >= 2 or
            types_appuis.count("simple") >= 2 or
            ((poutre.liaison_gauche == 0 or poutre.liaison_droite == 0) and len(poutre.appuis) > 0)
        ) 
        """cette condition_deux_liasons verifi si lg=0 et ld=0
        """ 
        condition_deux_liaisons_0 = (
            poutre.liaison_gauche == 0 and poutre.liaison_droite == 0
        )

        if condition:
            poutre.liaison_gauche = 0
            poutre.liaison_droite = 0
            poutre.deplacement = 0
            # Double vérification (poutre précédente et suivante)
            if i > 0: # synchronisation des lg et ld pour les poutres qui sont liees
                poutre_avant = poutres[i - 1]
                if poutre.liaison_gauche != poutre_avant.liaison_droite:
                    poutre.liaison_gauche = 0
                    poutre_avant.liaison_droite = 0
                    
            if i < len(poutres) - 1: # synchronisation des lg et ld pour les poutres qui sont liees
                poutre_apres = poutres[i + 1]
                if poutre.liaison_droite != poutre_apres.liaison_gauche:
                    poutre.liaison_droite = 0
                    poutre_apres.liaison_gauche = 0

        elif condition_deux_liaisons_0:
            poutre.deplacement = 0
            if i > 0: # synchronisation des lg et ld pour les poutres qui sont liees
                poutre_avant = poutres[i - 1]
                if poutre.liaison_gauche != poutre_avant.liaison_droite:
                    poutre.liaison_gauche = 0
                    poutre_avant.liaison_droite = 0
                    
            if i < len(poutres) - 1:# synchronisation des lg et ld pour les poutres qui sont liees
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
            if i > 0:
                poutre_avant = poutres[i - 1]
                if poutre.liaison_gauche != poutre_avant.liaison_droite:
                    poutre.liaison_gauche = 0
                    poutre_avant.liaison_droite = 0
            if i < len(poutres) - 1:
                poutre_apres = poutres[i + 1]
                if poutre.liaison_droite != poutre_apres.liaison_gauche:
                    poutre.liaison_droite = 0
                    poutre_apres.liaison_gauche = 0

        elif condition_deux_liaisons_0:
            poutre.deplacement = 0
            if i > 0:
                poutre_avant = poutres[i - 1]
                if poutre.liaison_gauche != poutre_avant.liaison_droite:
                    poutre.liaison_gauche = 0
                    poutre_avant.liaison_droite = 0
            if i < len(poutres) - 1:
                poutre_apres = poutres[i + 1]
                if poutre.liaison_droite != poutre_apres.liaison_gauche:
                    poutre.liaison_droite = 0
                    poutre_apres.liaison_gauche = 0
