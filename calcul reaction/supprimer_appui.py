#C'est le deuxieme code pour la reastion
# Elle permet de enlever l'appui au niveau de la section ou on veut calculer la ligne d'influence de la section

def supprimer_appui_a_la_section(poutres, abscisse_de_la_section):
    """
    Pour la ligne d'influence de la réaction :
    - L'utilisateur donne une abscisse où se trouve un appui.
    - On supprime cet appui (réaction fictive), sans découpe de poutre.
    - A ne pas oublier, pour le code principale il faut veuillez a ce qu'on bien un appui au niveau de la section c'est une fois apres ca 
     qu'on va appeler notre fonction sinon on dit a l'utilisateur qu'il y a une erreur.
    """
    for poutre in poutres:
        poutre.appuis = [a for a in poutre.appuis if a.position != abscisse_de_la_section]
        # Comment ca marche
        # On parcours notre liste des appuis qu'on a deja et on enleve l'appui dont la position coincide avec l'abscisse de la section
        # A noter que le code ne verifier pas si on a un appui au niveau de la section, cette etape doit etre code au niveau du fichier principale
        # avant d'appeler la fontion
    return poutres
