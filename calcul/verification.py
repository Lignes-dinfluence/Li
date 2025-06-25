def verifier_et_synchroniser(poutres):
    """
    Pour chaque poutre :
      - Si encastrement parmi les appuis
      - OU si 2 types d'appuis ou plus
      - OU si 2 appuis simples ou plus
      - OU (si liaison_gauche == 0 ou liaison_droite == 0 ET au moins un appui sur la poutre)
      - OU (si liaison_gauche == 0 ET liaison_droite == 0) => alors SEULEMENT deplacement=0
    alors :
      - liaison_gauche = 0
      - liaison_droite = 0
      - deplacement = 0
      - synchroniser la liaison_gauche de la poutre suivante (si existe)
    """
    for i in range(len(poutres)):
        poutre = poutres[i]
        types_appuis = [a['type'] for a in poutre.appuis]

        # Conditions principales
        condition_encastrement = "encastrement" in types_appuis
        condition_types_diff = len(set(types_appuis)) >= 2
        condition_deux_simples = types_appuis.count("simple") >= 2
        condition_liaison0_appui = (
            (poutre.liaison_gauche == 0 or poutre.liaison_droite == 0)
            and len(poutre.appuis) > 0
        )

        # Nouvelle condition : les deux liaisons déjà à 0
        condition_deux_liaisons_0 = (
            poutre.liaison_gauche == 0 and poutre.liaison_droite == 0
        )

        if (condition_encastrement
            or condition_types_diff
            or condition_deux_simples
            or condition_liaison0_appui):
            poutre.liaison_gauche = 0
            poutre.liaison_droite = 0
            poutre.deplacement = 0
            # Synchroniser la liaison_gauche de la poutre suivante si existe
            if i < len(poutres) - 1:
                poutres[i+1].liaison_gauche = poutre.liaison_droite
        elif condition_deux_liaisons_0:
            poutre.deplacement = 0  # On change SEULEMENT le déplacement
