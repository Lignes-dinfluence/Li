# C'est le 4e code
# Elle consiste a attribuer (je sais que ce n'est pas le bon mot) a chaque poutre une classe demidroite pour pouvoir tracer la Li
# Pour chaque demidroite on a :
     # xdebut
     # xfin
     # longueur
     # lg, ld, deplacement
     
class DemiDroite: # pour  chaque demidroite on peut connaitre sa pente, des points, son equation
    def __init__(self, x_start, x_end, deplacement_is_zero=False):
        self.x_start = x_start
        self.x_end = x_end
        self.eq_known = False
        self.m = None      # pente
        self.x_p = None    # abscisse d'un point connu
        self.y_p = None    # ordonnée du point connu
        self.pt_list = []  # liste de ponts connue tuples (x, y)
        self.eq = None     # lambda x: y(x)
        self.deplacement_is_zero = deplacement_is_zero
    #on peut tracer la demidroite si on connait le pente m ou un point (x_p , y_p)
    def set_pente_point(self, m, x_p, y_p):
        self.m = m
        self.x_p = x_p
        self.y_p = y_p
        self.eq = lambda x: m * (x - x_p) + y_p
        self.eq_known = True
        
    #on peut tracer la demidroite si on connait deux point 
    def set_eq_deux_points(self, x0, y0, x1, y1):
        if x1 == x0:
            self.m = 0.0
        else:
            self.m = (y1 - y0) / (x1 - x0)
        self.x_p = x0
        self.y_p = y0
        self.eq = lambda x: self.m * (x - x0) + y0
        self.eq_known = True
        
    #si on connait que l'equation est une constante
    def set_eq_constante(self, y_val):
        self.m = 0
        self.x_p = self.x_start
        self.y_p = y_val
        self.eq = lambda x: y_val
        self.eq_known = True

# on cree une demidroite pour chaque poutre
def creer_demi_droites_reaction(poutres):
    demi_droites = []
    for poutre in poutres:
        demi = DemiDroite(
            poutre.abscisse_depart,
            poutre.abscisse_arrivee,
            poutre.deplacement == 0
        )
        demi_droites.append(demi)
    return demi_droites

# on applique la logique selon les cas pour le tracer de la poutre ou on a enlevé l'appui      
def appliquer_grand_tableau_reaction(demi_droites, poutres, abscisse_section):
    """
    Applique la logique complète à chaque demi-droite de la réaction, 
    avec des if/elif/else pour la lisibilité.
    """
    for demi, poutre in zip(demi_droites, poutres):
        # 1. Déplacement bloqué alors y=0
        if demi.deplacement_is_zero:
            demi.set_eq_constante(0)

        # 2. Appui à gauche de la section 
        elif any(appui.position < abscisse_section for appui in poutre.appuis):
            # On prend le premier appui à gauche (le plus proche)
            appui = [a for a in poutre.appuis if a.position < abscisse_section][0]
            pente = 1 / (abscisse_section - appui.position)
            demi.set_pente_point(pente, appui.position, 0)

        # 3. Appui à droite de la section
        elif any(appui.position > abscisse_section for appui in poutre.appuis):
            # On prend le premier appui à droite 
            appui = [a for a in poutre.appuis if a.position > abscisse_section][0]
            pente = -1 / (appui.position - abscisse_section)
            demi.set_pente_point(pente, appui.position, 0)

        # 4. Liaison gauche ouverte
        elif getattr(poutre, "liaison_gauche", 1) == 0:
            pente = 1 / (abscisse_section - demi.x_start)
            demi.set_pente_point(pente, demi.x_start, 0)

        # 5. Liaison droite ouverte
        elif getattr(poutre, "liaison_droite", 1) == 0:
            pente = -1 / (demi.x_end - abscisse_section)
            demi.set_pente_point(pente, demi.x_end, 0)

        # 6. Aucun des cas précédents : y = 1
        else:
            demi.set_eq_constante(1)

#on applique cette logique pour savoir si pour les autres poutres si on connait l'equation deja ou si on connait des un point ou si 
# on ne connait rien en vue de la prepapration pour la propagation
def appliquer_regles_simples_reaction(demi, poutre):
    # Déplacement nul, si on trouve que le deplacement =0 alors y=0
    if demi.deplacement_is_zero:
        demi.set_eq_constante(0)
    # Appuis, si il y a un appui alors on connait les coordonnees de ce point qui est (x_appui, 0)
    for appui in poutre.appuis:
        demi.pt_list.append((appui.position, 0))
    # Liaisons, si une des lg ou ld = 0 alors on connait (xdebut,0) ou (xfin, 0)
    if hasattr(poutre, "liaison_gauche") and poutre.liaison_gauche == 0:
        demi.pt_list.append((poutre.abscisse_depart, 0))
    if hasattr(poutre, "liaison_droite") and poutre.liaison_droite == 0:
        demi.pt_list.append((poutre.abscisse_arrivee, 0))

#La fonction permet de propager les valeurs des extremités pour pouvoir trouver comment tracer toutes les demidroites,
# selon si on connait l'equation ou deux points etccccccc
def propagation_equations_reaction(demi_droites):
    n = len(demi_droites) # n= nombre de demidroite creer
    change = True
    while change: # une boucle
        change = False

        # 1. Calcul des équations pour ceux qui ont 2 points
        for d in demi_droites:
            if d.deplacement_is_zero:
                d.set_eq_constante(0)
                continue
            if not d.eq_known and len(d.pt_list) == 2:
                (x0, y0), (x1, y1) = d.pt_list
                d.set_eq_deux_points(x0, y0, x1, y1)
                change = True

        # 2. Propagation des points aux voisins
        for i, d in enumerate(demi_droites):
            if d.eq_known: #verifie d'abors si l'equation est connue ensuite regarde à :
                # Gauche
                if i > 0 and len(demi_droites[i-1].pt_list) < 2: # si on a une une demidroite a gauche et si on connait moins de 2 pts
                    y_end = d.eq(demi_droites[i-1].x_end) # alors on prend le y et on le donne a la demidroite de gauche
                    if (demi_droites[i-1].x_end, y_end) not in demi_droites[i-1].pt_list:  # et s'il s'avère qu'on ne connaissait pas ce pt
                        demi_droites[i-1].pt_list.append((demi_droites[i-1].x_end, y_end)) # on l'ajoute alors
                        change = True
                # Droite
                if i < n-1 and len(demi_droites[i+1].pt_list) < 2: # si on a une une demidroite a droite  et si on connait moins de 2 pts
                    y_start = d.eq(demi_droites[i+1].x_start) # alors on prend le y et on le donne a la demidroite de droite
                    if (demi_droites[i+1].x_start, y_start) not in demi_droites[i+1].pt_list: # et s'il s'avère qu'on ne connaissait pas ce pt
                        demi_droites[i+1].pt_list.append((demi_droites[i+1].x_start, y_start)) # on l'ajoute alors
                        change = True 
                        # la fin de la boucle while

    # 3. Héritage horizontal pour les segments non résolus, si on termine la boucle et qu'il y a encore des demidroites dont on a pas d'equation alors
    for i, d in enumerate(demi_droites):
        if d.deplacement_is_zero:
            d.set_eq_constante(0)
            continue
        if not d.eq_known: # si on connait pas son equation
            if i < n-1 and demi_droites[i+1].eq_known: # on regarde si ce n'est pas la derniere alors
                y_ref = demi_droites[i+1].eq(d.x_end) # on prend la valeur yfin_i+1 de la  demidroite suivante
                d.set_eq_constante(y_ref) # et on dit que y = yfin_i+1
                
            elif i > 0 and demi_droites[i-1].eq_known: # on regarde si ce n'est pas la premiere alors
                y_ref = demi_droites[i-1].eq(d.x_start) # on prend la valeur ydebut_i-1 de la demidroite avant
                d.set_eq_constante(y_ref) # et on dit que y = ydebut_i-1

    # 4. Forçage ultime (héritage double, gauche/droite), apres le 3 alors on passe a ca pour determiner le reste
    for i, d in enumerate(demi_droites):
        if not d.eq_known and len(d.pt_list) == 1: # on ne coonait pas l'equation et il y a un seul point alors
            
            # Ajoute un point du voisin de droite si possible, c'est a dire si a  droite on connait l'equation 
            if i < n-1 and demi_droites[i+1].eq_known:
                y_val = demi_droites[i+1].eq(d.x_end) # alors on prend son y et on le donne a notre poutre etudier
                if (d.x_end, y_val) not in d.pt_list: # juste on veirifie si on connait deja point ou pas
                    d.pt_list.append((d.x_end, y_val))
                    
            # Ajoute un point du voisin de gauche si possible ( meme chose qu'en haut)
            if i > 0 and demi_droites[i-1].eq_known:
                y_val = demi_droites[i-1].eq(d.x_start)
                if (d.x_start, y_val) not in d.pt_list:
                    d.pt_list.append((d.x_start, y_val))
            # Si après ça on a deux points, on impose la droite !
            if len(d.pt_list) == 2:
                (x0, y0), (x1, y1) = d.pt_list
                d.set_eq_deux_points(x0, y0, x1, y1)

    return demi_droites

# c'est maintenant tout  le travail, cette fonction appelle les autres ci dessus dans l'ordre parfait pour pouvoir determiner toutes les equations
def traiter_demi_droites_reaction(poutres, abscisse_section):
    """
    Calcule toutes les demi-droites de la réaction pour la structure.
    - poutres : liste de poutres modifiées (après suppression d'appui)
    - abscisse_section : abscisse de la section étudiée
    """
    #d'abors on creer notre liste de demidroite
    demi_droites = creer_demi_droites_reaction(poutres)

    # en suite on Trouver l’index du segment qui contient la section
    for i, poutre in enumerate(poutres):
      if poutre.abscisse_depart < abscisse_section < poutre.abscisse_arrivee:
        index_section = i
        break
      if abs(poutre.abscisse_depart - abscisse_section) < 1e-9:
        index_section = i
        break
      if abs(poutre.abscisse_arrivee - abscisse_section) < 1e-9:
        index_section = i
        break


    # Application de la logique principale sur le segment contenant la section
    if index_section is not None:
        appliquer_grand_tableau_reaction(
            [demi_droites[index_section]],
            [poutres[index_section]],
            abscisse_section
        )
    
    # Application des règles simples sur les autres segments
    for i, (demi, poutre) in enumerate(zip(demi_droites, poutres)):
        if i != index_section:
            appliquer_regles_simples_reaction(demi, poutre)
    # Et on fini par la propagation pour determiner toute les equations
    demi_droites = propagation_equations_reaction(demi_droites)

    return demi_droites

