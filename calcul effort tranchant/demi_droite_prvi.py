# C'est le 4e code
# Elle consiste a attribuer (je sais que ce n'est pas le bon mot) a chaque poutre une classe demidroite pour pouvoir tracer la Li
# Pour chaque demidroite on a :
     # xdebut
     # xfin
     # longueur
     # lg, ld, deplacement

class DemiDroite:  # pour  chaque demidroite on peut connaitre sa pente, des points, son equation
    def __init__(self, x_start, x_end, deplacement_is_zero=False):
        self.x_start = x_start
        self.x_end = x_end
        self.eq_known = False
        self.m = None      # pente
        self.x_p = None    # abscisse d'un point connu
        self.y_p = None    # ordonnée du point connu
        self.pt_list = []  # liste de tuples (x, y)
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
def creer_demi_droites(poutres_decoupees):
    demi_droites = []
    for poutre in poutres_decoupees:
        demi = DemiDroite(
            poutre.abscisse_depart,
            poutre.abscisse_arrivee,
            poutre.deplacement == 0
        )
        demi_droites.append(demi)
    return demi_droites

# on applique la logique selon les cas pour le tracer des deux poutres de la section      
def appliquer_grand_tableau_aux_sections(demi_droites, poutres_decoupees, index_gauche, index_droite, abscisse_de_la_section):
    if index_gauche is not None:
        demi = demi_droites[index_gauche]
        appliquer_grand_tableau(demi, poutres_decoupees, index_gauche, index_droite, "gauche", abscisse_de_la_section)
    if index_droite is not None:
        demi = demi_droites[index_droite]
        appliquer_grand_tableau(demi, poutres_decoupees, index_gauche, index_droite, "droite", abscisse_de_la_section)

        
def appliquer_grand_tableau(demi, poutres_decoupees, index_gauche, index_droite, position, abscisse_de_la_section):
    """
    Applique la logique effort tranchant aux demi-droites issues de la découpe.
    - demi : l'objet DemiDroite à remplir
    - poutres_decoupees : liste des poutres après découpe
    - index_gauche, index_droite : indices des poutres autour de la section
    - position : "gauche" ou "droite"
    """
    
    # Cas 1 : On a que le corps de droite (section tout à gauche)
    if position == "droite" and index_gauche is None:
        poutre = poutres_decoupees[index_droite]
        if poutre.deplacement == 0:
            demi.set_eq_constante(0)
            return
        elif len(poutre.appuis) > 0:
            x_appui = poutre.appuis[0].position
            pente = -1 / (x_appui - demi.x_start)
            demi.set_pente_point(pente, x_appui, 0)
            return
        elif hasattr(poutre, "liaison_droite") and poutre.liaison_droite == 0:
            pente = 1 / (demi.x_end - demi.x_start)
            demi.set_pente_point(pente, demi.x_end, 0)
            return
        else:
            demi.set_eq_constante(1)
            return

    # Cas 2 : On a que le corps de gauche (section tout à droite)
    if position == "gauche" and index_droite is None:
        poutre = poutres_decoupees[index_gauche]
        if poutre.deplacement == 0:
            demi.set_eq_constante(0)
            return
        elif len(poutre.appuis) > 0:
            x_appui = poutre.appuis[0].position
            pente = -1 / (demi.x_end - x_appui)
            demi.set_pente_point(pente, x_appui, 0)
            return
        elif hasattr(poutre, "liaison_gauche") and poutre.liaison_gauche == 0:
            pente = -1 / (demi.x_end - demi.x_start)
            demi.set_pente_point(pente, demi.x_start, 0)
            return
        else:
            demi.set_eq_constante(-1)
            return

    # Cas 3 : On a les deux corps (section à l'intérieur)
    if index_gauche is not None and index_droite is not None:
        poutre_g = poutres_decoupees[index_gauche]
        poutre_d = poutres_decoupees[index_droite]

        # Sous-cas 1 : Les deux déplacements sont nuls
        if poutre_g.deplacement == 0 and poutre_d.deplacement == 0:
            demi.set_eq_constante(0)
            return

        # Sous-cas 2 : Déplacement gauche = 0, droite ≠ 0
        if position == "gauche" and poutre_g.deplacement == 0 and poutre_d.deplacement != 0:
            demi.set_eq_constante(0)
            return
        if position == "droite" and poutre_g.deplacement == 0 and poutre_d.deplacement != 0:
            demi.set_eq_constante(1)
            return

        # Sous-cas 3 : Déplacement droite = 0, gauche ≠ 0
        if position == "droite" and poutre_g.deplacement != 0 and poutre_d.deplacement == 0:
            demi.set_eq_constante(0)
            return
        if position == "gauche" and poutre_g.deplacement != 0 and poutre_d.deplacement == 0:
            demi.set_eq_constante(-1)
            return

        # Sous-cas 4 : Les deux déplacements ≠ 0 (grand tableau)
        if poutre_g.deplacement != 0 and poutre_d.deplacement != 0:
            # Liaison droite du corps gauche bloquée
            if hasattr(poutre_g, "liaison_droite") and poutre_g.liaison_droite == 0:
                if len(poutre_d.appuis) > 0:
                    x_appui_d = poutre_d.appuis[0].position
                    pente = -1 / (x_appui_d - poutre_d.abscisse_depart)
                    if position == "gauche":
                        demi.set_pente_point(pente, poutre_g.abscisse_arrivee, 0)
                    else:
                        demi.set_pente_point(pente, x_appui_d, 0)
                    return
                else:
                    pente = -1 / (poutre_d.abscisse_arrivee - poutre_d.abscisse_depart)
                    if position == "gauche":
                        demi.set_pente_point(pente, poutre_g.abscisse_arrivee, 0)
                    else:
                        demi.set_pente_point(pente, poutre_d.abscisse_arrivee, 0)
                    return

            # Liaison gauche du corps droite bloquée
            if hasattr(poutre_d, "liaison_gauche") and poutre_d.liaison_gauche == 0:
                if len(poutre_g.appuis) > 0:
                    x_appui_g = poutre_g.appuis[0].position
                    pente = -1 / (poutre_g.abscisse_arrivee - x_appui_g)
                    if position == "gauche":
                        demi.set_pente_point(pente, x_appui_g, 0)
                    else:
                        demi.set_pente_point(pente, poutre_d.abscisse_depart, 0)
                    return
                else:
                    pente = -1 / (poutre_g.abscisse_arrivee - poutre_g.abscisse_depart)
                    if position == "gauche":
                        demi.set_pente_point(pente, poutre_g.abscisse_depart, 0)
                    else:
                        demi.set_pente_point(pente, poutre_d.abscisse_depart, 0)
                    return

            # Les deux ont des appuis
            if len(poutre_g.appuis) > 0 and len(poutre_d.appuis) > 0:
                x_appui_g = poutre_g.appuis[0].position
                x_appui_d = poutre_d.appuis[0].position
                pente = -1 / (x_appui_d - x_appui_g)
                if position == "gauche":
                    demi.set_pente_point(pente, x_appui_g, 0)
                else:
                    demi.set_pente_point(pente, x_appui_d, 0)
                return

            # Seul droite a un appui
            if len(poutre_g.appuis) == 0 and len(poutre_d.appuis) > 0:
                x_appui_d = poutre_d.appuis[0].position
                pente = -1 / (x_appui_d - poutre_g.abscisse_depart)
                if position == "gauche":
                    demi.set_pente_point(pente, poutre_g.abscisse_depart, 0)
                else:
                    demi.set_pente_point(pente, x_appui_d, 0)
                return

            # Seul gauche a un appui
            if len(poutre_g.appuis) > 0 and len(poutre_d.appuis) == 0:
                x_appui_g = poutre_g.appuis[0].position
                pente = -1 / (poutre_d.abscisse_arrivee - x_appui_g)
                if position == "gauche":
                    demi.set_pente_point(pente, x_appui_g, 0)
                else:
                    demi.set_pente_point(pente, poutre_d.abscisse_arrivee, 0)
                return

            # Aucun n'a d'appui
            if len(poutre_g.appuis) == 0 and len(poutre_d.appuis) == 0:
                pente = -1 / (poutre_d.abscisse_arrivee - poutre_g.abscisse_depart)
                if position == "gauche":
                    demi.set_pente_point(pente, poutre_g.abscisse_depart, 0)
                else:
                    demi.set_pente_point(pente, poutre_d.abscisse_arrivee, 0)
                return

def propagation_equations_gauche(dlist, index_gauche):
    n = len(dlist)
    change = True
    while change:
        change = False

        # Passe 1 : calcul des équations pour ceux qui ont 2 points
        for i in range(0, index_gauche + 1):
            d = dlist[i]
            if d.deplacement_is_zero:
                d.set_eq_constante(0)
                continue
            if not d.eq_known and len(d.pt_list) == 2:
                (x0, y0), (x1, y1) = d.pt_list
                d.set_eq_deux_points(x0, y0, x1, y1)
                change = True

        # Passe 2 : propagation des points aux voisins
        for i in range(0, index_gauche + 1):
            d = dlist[i]
            if d.eq_known:
                # Gauche
                if i > 0 and len(dlist[i-1].pt_list) < 2:
                    y_end = d.eq(dlist[i-1].x_end)
                    if (dlist[i-1].x_end, y_end) not in dlist[i-1].pt_list:
                        dlist[i-1].pt_list.append((dlist[i-1].x_end, y_end))
                        change = True
                # Droite        
                if i < index_gauche and len(dlist[i+1].pt_list) < 2:
                    y_start = d.eq(dlist[i+1].x_start)
                    if (dlist[i+1].x_start, y_start) not in dlist[i+1].pt_list:
                        dlist[i+1].pt_list.append((dlist[i+1].x_start, y_start))
                        change = True

    # Passe 3 : héritage horizontal pour les segments non résolus
    for i in range(0, index_gauche + 1):
        d = dlist[i]
        if d.deplacement_is_zero:
            d.set_eq_constante(0)
            continue
        if not d.eq_known:
            if i < index_gauche and dlist[i+1].eq_known:
                y_ref = dlist[i+1].eq(d.x_end)
                d.set_eq_constante(y_ref)
            elif i > 0 and dlist[i-1].eq_known:
                y_ref = dlist[i-1].eq(d.x_start)
                d.set_eq_constante(y_ref)

    # Passe 4 : forçage ultime (héritage double, gauche/droite)
    for i in range(0, index_gauche + 1):
        d = dlist[i]
        if not d.eq_known and len(d.pt_list) == 1:
            if i < index_gauche and dlist[i+1].eq_known:
                y_val = dlist[i+1].eq(d.x_end)
                if (d.x_end, y_val) not in d.pt_list:
                    d.pt_list.append((d.x_end, y_val))
            if i > 0 and dlist[i-1].eq_known:
                y_val = dlist[i-1].eq(d.x_start)
                if (d.x_start, y_val) not in d.pt_list:
                    d.pt_list.append((d.x_start, y_val))
            if len(d.pt_list) == 2:
                (x0, y0), (x1, y1) = d.pt_list
                d.set_eq_deux_points(x0, y0, x1, y1)
    return dlist

def propagation_equations_droite(dlist, index_droite):
    n = len(dlist)
    change = True
    while change:
        change = False

        # Passe 1 : calcul des équations pour ceux qui ont 2 points
        for i in range(index_droite, n):
            d = dlist[i]
            if d.deplacement_is_zero:
                d.set_eq_constante(0)
                continue
            if not d.eq_known and len(d.pt_list) == 2:
                (x0, y0), (x1, y1) = d.pt_list
                d.set_eq_deux_points(x0, y0, x1, y1)
                change = True

        # Passe 2 : propagation des points aux voisins
        for i in range(index_droite, n):
            d = dlist[i]
            if d.eq_known:
                # Gauche
                if i > index_droite and len(dlist[i-1].pt_list) < 2:
                    y_end = d.eq(dlist[i-1].x_end)
                    if (dlist[i-1].x_end, y_end) not in dlist[i-1].pt_list:
                        dlist[i-1].pt_list.append((dlist[i-1].x_end, y_end))
                        change = True
                # Droite        
                if i < n-1 and len(dlist[i+1].pt_list) < 2:
                    y_start = d.eq(dlist[i+1].x_start)
                    if (dlist[i+1].x_start, y_start) not in dlist[i+1].pt_list:
                        dlist[i+1].pt_list.append((dlist[i+1].x_start, y_start))
                        change = True

    # Passe 3 : héritage horizontal pour les segments non résolus
    for i in range(index_droite, n):
        d = dlist[i]
        if d.deplacement_is_zero:
            d.set_eq_constante(0)
            continue
        if not d.eq_known:
            if i < n-1 and dlist[i+1].eq_known:
                y_ref = dlist[i+1].eq(d.x_end)
                d.set_eq_constante(y_ref)
            elif i > index_droite and dlist[i-1].eq_known:
                y_ref = dlist[i-1].eq(d.x_start)
                d.set_eq_constante(y_ref)

    # Passe 4 : forçage ultime (héritage double, gauche/droite)
    for i in range(index_droite, n):
        d = dlist[i]
        if not d.eq_known and len(d.pt_list) == 1:
            if i < n-1 and dlist[i+1].eq_known:
                y_val = dlist[i+1].eq(d.x_end)
                if (d.x_end, y_val) not in d.pt_list:
                    d.pt_list.append((d.x_end, y_val))
            if i > index_droite and dlist[i-1].eq_known:
                y_val = dlist[i-1].eq(d.x_start)
                if (d.x_start, y_val) not in d.pt_list:
                    d.pt_list.append((d.x_start, y_val))
            if len(d.pt_list) == 2:
                (x0, y0), (x1, y1) = d.pt_list
                d.set_eq_deux_points(x0, y0, x1, y1)
    return dlist


def appliquer_regles_simples(demi, poutre):
    # Déplacement nul ⇒ effort tranchant nul partout
    if poutre.deplacement == 0:
        demi.set_eq_constante(0)
    # Appuis ⇒ point connu à (x_appui, 0)
    for appui in poutre.appuis:
        demi.pt_list.append((appui.position, 0))
    # Liaisons bloquées ⇒ point connu à l’extrémité correspondante
    if hasattr(poutre, "liaison_gauche") and poutre.liaison_gauche == 0:
        demi.pt_list.append((poutre.abscisse_depart, 0))
    if hasattr(poutre, "liaison_droite") and poutre.liaison_droite == 0:
        demi.pt_list.append((poutre.abscisse_arrivee, 0))


def traiter_demi_droites_apres_decoupe(poutres_decoupees, abscisse_de_la_section, index_gauche, index_droite):
    demi_droites = creer_demi_droites(poutres_decoupees)
    appliquer_grand_tableau_aux_sections(demi_droites, poutres_decoupees, index_gauche, index_droite,abscisse_de_la_section)
    for i, demi in enumerate(demi_droites):
        if i != index_gauche and i != index_droite:
            appliquer_regles_simples(demi, poutres_decoupees[i])
    if index_gauche is not None:
        propagation_equations_gauche(demi_droites, index_gauche)
    if index_droite is not None:
        propagation_equations_droite(demi_droites, index_droite)
    return demi_droites

