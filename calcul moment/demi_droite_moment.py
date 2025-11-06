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
def appliquer_grand_tableau_aux_sections(demi_droites, poutres_decoupees, index_gauche, index_droite):
    """
    on identifie les deux poutres de section et on applique une autre fonction
    appelé  appliquer_grand_tableau
    """
    # Section à gauche
    if index_gauche is not None:
        demi = demi_droites[index_gauche]
        appliquer_grand_tableau(demi, poutres_decoupees, index_gauche, index_droite, position="gauche")

    # Section à droite
    if index_droite is not None:
        demi = demi_droites[index_droite]
        appliquer_grand_tableau(demi, poutres_decoupees, index_gauche, index_droite, position="droite")

def appliquer_grand_tableau(demi, poutres_decoupees, index_gauche, index_droite, position):
    """
    Applique la logique ( les formes que les 2 poutres de section peuvent prendre) à la demi-droite concernée (gauche ou droite de la coupe).
    
    """
    poutre = None
    if position == "gauche":
        poutre = poutres_decoupees[index_gauche]
    elif position == "droite":
        poutre = poutres_decoupees[index_droite]

    # CAS EXEMPLE 1 : déplacement nul -> y(x)=0
    if poutre.deplacement == 0:
        demi.set_eq_constante(0)
        return
    # Cas 1a : Seulement la gauche existe, déplacement ≠ 0
    if position == "gauche" and index_droite is None:
        demi.set_pente_point(1, demi.x_end, 0)
        return

    # Cas 2a : Seulement la droite existe, déplacement ≠ 0
    if position == "droite" and index_gauche is None:
        demi.set_pente_point(-1, demi.x_start, 0)
        return
    # Cas 3 : Les deux existent, déplacements nuls pour les deux
    if index_gauche is not None and index_droite is not None:
        poutre_g = poutres_decoupees[index_gauche]
        poutre_d = poutres_decoupees[index_droite]
        if poutre_g.deplacement == 0 and poutre_d.deplacement == 0:
            demi.set_eq_constante(0)
            return
        # Cas 4 : Gauche ≠ 0, droite = 0 (pour la poutre de gauche)
    if (position == "gauche" and index_gauche is not None and index_droite is not None):
        poutre_g = poutres_decoupees[index_gauche]
        poutre_d = poutres_decoupees[index_droite]
        if poutre_g.deplacement != 0 and poutre_d.deplacement == 0:
            demi.set_pente_point(1, demi.x_end, 0)
            return

    # Cas 5 : Gauche = 0, droite ≠ 0 (pour la poutre de droite)
    if (position == "droite" and index_gauche is not None and index_droite is not None):
        poutre_g = poutres_decoupees[index_gauche]
        poutre_d = poutres_decoupees[index_droite]
        if poutre_g.deplacement == 0 and poutre_d.deplacement != 0:
            demi.set_pente_point(-1, demi.x_start, 0)
            return
        # Cas 6 : Gauche ≠ 0, droite ≠ 0 (les deux existent)
    if (index_gauche is not None and index_droite is not None):
        poutre_g = poutres_decoupees[index_gauche]
        poutre_d = poutres_decoupees[index_droite]
        if poutre_g.deplacement != 0 and poutre_d.deplacement != 0:
            # Ici tu dois distinguer selon la présence d'appuis
            gauche_appui = len(poutre_g.appuis) > 0
            droite_appui = len(poutre_d.appuis) > 0

            L_g = poutre_g.abscisse_arrivee - poutre_g.abscisse_depart
            L_d = poutre_d.abscisse_arrivee - poutre_d.abscisse_depart
            x_deb_g = poutre_g.abscisse_depart
            x_appui_g = poutre_g.appuis[0].position if gauche_appui else None
            x_deb_d = poutre_d.abscisse_depart
            x_appui_d = poutre_d.appuis[0].position if droite_appui else None
            x_fin_d = poutre_d.abscisse_arrivee

            # 6.1 Aucun appui
            if not gauche_appui and not droite_appui:
                if position == "gauche":
                    m = L_d / (L_g + L_d)
                    demi.set_pente_point(m, x_deb_g, 0)
                elif position == "droite":
                    m = L_d / (L_g + L_d) - 1
                    demi.set_pente_point(m, x_fin_d, 0)
                return

            # 6.2 Appui à droite seulement
            elif not gauche_appui and droite_appui:
                if position == "gauche":
                    m = (x_appui_d - x_deb_d) / (x_appui_d - x_deb_g)
                    demi.set_pente_point(m, x_deb_g, 0)
                elif position == "droite":
                    m = (x_appui_d - x_deb_d) / (x_appui_d - x_deb_g) - 1
                    demi.set_pente_point(m, x_appui_d, 0)
                return

            # 6.3 Appui à gauche seulement
            elif gauche_appui and not droite_appui:
                if position == "gauche":
                    m = L_d / (x_fin_d - x_appui_g)
                    demi.set_pente_point(m, x_appui_g, 0)
                elif position == "droite":
                    m = L_d / (x_fin_d - x_appui_g) - 1
                    demi.set_pente_point(m, x_fin_d, 0)
                return

            # 6.4 Appui à gauche et à droite
            elif gauche_appui and droite_appui:
                if position == "gauche":
                    m = (x_appui_d - x_deb_d) / (x_appui_d - x_appui_g)
                    demi.set_pente_point(m, x_appui_g, 0)
                elif position == "droite":
                    m = (x_appui_d - x_deb_d) / (x_appui_d - x_appui_g) - 1
                    demi.set_pente_point(m, x_appui_d, 0)
                return

#on applique cette logique pour savoir si pour les autres poutres si on connait l'equation deja ou si on connait des un point ou si 
# on ne connait rien en vue de la prepapration pour la propagation
def appliquer_regles_simples(demi, poutre):
    # Déplacement nul, si on trouve que le deplacement =0 alors y=0
    if poutre.deplacement == 0:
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
def propagation_equations(dlist):
    n = len(dlist) # n= nombre de demidroite creer
    change = True
    while change: # une boucle
        change = False

        # Passe 1 : calcul des équations pour ceux qui ont 2 points
        for d in dlist:
            if d.deplacement_is_zero:
                d.set_eq_constante(0)
                continue
            if not d.eq_known and len(d.pt_list) == 2:
                (x0, y0), (x1, y1) = d.pt_list
                d.set_eq_deux_points(x0, y0, x1, y1)
                change = True

        # Passe 2 : propagation des points aux voisins
        for i, d in enumerate(dlist):
            if d.eq_known: #verifie d'abors si l'equation est connue ensuite regarde à :
                # Gauche
                if i > 0 and len(dlist[i-1].pt_list) < 2: # si on a une une demidroite a gauche et si on connait moins de 2 pts
                    y_end = d.eq(dlist[i-1].x_end) # alors on prend le y et on le donne a la demidroite de gauche
                    if (dlist[i-1].x_end, y_end) not in dlist[i-1].pt_list: # et s'il s'avère qu'on ne connaissait pas ce pt
                        dlist[i-1].pt_list.append((dlist[i-1].x_end, y_end))  # on l'ajoute alors
                        change = True
                # Droite        
                if i < n-1 and len(dlist[i+1].pt_list) < 2:
                    y_start = d.eq(dlist[i+1].x_start)
                    if (dlist[i+1].x_start, y_start) not in dlist[i+1].pt_list:
                        dlist[i+1].pt_list.append((dlist[i+1].x_start, y_start))
                        change = True
                         # la fin de la boucle while

    # Passe 3 : héritage horizontal pour les segments non résolus,  si on termine la boucle et qu'il y a encore des demidroites dont on a pas d'equation alors
    for i, d in enumerate(dlist):
        if d.deplacement_is_zero:
            d.set_eq_constante(0)
            continue
        if not d.eq_known:
            if i < n-1 and dlist[i+1].eq_known:
                y_ref = dlist[i+1].eq(d.x_end)
                d.set_eq_constante(y_ref)
            elif i > 0 and dlist[i-1].eq_known:
                y_ref = dlist[i-1].eq(d.x_start)
                d.set_eq_constante(y_ref)

    # Passe 4 : forçage ultime (héritage double, gauche/droite),  apres le 3 alors on passe a ca pour determiner le reste
    for i, d in enumerate(dlist):
        if not d.eq_known and len(d.pt_list) == 1:
            # Ajoute un point du voisin de droite si possible, c'est a dire si a  droite on connait l'equation 
            if i < n-1 and dlist[i+1].eq_known:
                y_val = dlist[i+1].eq(d.x_end)
                if (d.x_end, y_val) not in d.pt_list:
                    d.pt_list.append((d.x_end, y_val))
            # Ajoute un point du voisin de gauche si possible
            if i > 0 and dlist[i-1].eq_known:
                y_val = dlist[i-1].eq(d.x_start)
                if (d.x_start, y_val) not in d.pt_list:
                    d.pt_list.append((d.x_start, y_val))
            # Si après ça on a deux points, on impose la droite !
            if len(d.pt_list) == 2:
                (x0, y0), (x1, y1) = d.pt_list
                d.set_eq_deux_points(x0, y0, x1, y1)

    return dlist

# --- UTILISATION PRINCIPALE ---
# c'est maintenant tout  le travail, cette fonction appelle les autres ci dessus dans l'ordre parfait pour pouvoir determiner toutes les equations

def traiter_demi_droites_apres_decoupe(poutres_decoupees, abscisse_section):
    # ==== Recherche automatique des indices autour de la coupe ====
    index_gauche = None
    index_droite = None

    # Cas général : section à l'intérieur d'une poutre
    for i, poutre in enumerate(poutres_decoupees):
        if poutre.abscisse_depart < abscisse_section < poutre.abscisse_arrivee:
            index_gauche = i
            index_droite = i + 1 if i + 1 < len(poutres_decoupees) else None
            break

    # Cas spécial : section pile sur un noeud (débuts/fins de poutre)
    if index_gauche is None and index_droite is None:
        for i, poutre in enumerate(poutres_decoupees):
            if abs(poutre.abscisse_depart - abscisse_section) < 1e-9:
                index_gauche = None
                index_droite = i
                break
            if abs(poutre.abscisse_arrivee - abscisse_section) < 1e-9 and i < len(poutres_decoupees) - 1:
                index_gauche = i
                index_droite = i + 1
                break
            if abs(poutre.abscisse_arrivee - abscisse_section) < 1e-9 and i == len(poutres_decoupees) - 1:
                index_gauche = i
                index_droite = None
                break

    # Sécurité : section hors domaine
    if index_gauche is None and index_droite is None:
        raise ValueError(f"Aucune demi-droite trouvée autour de x = {abscisse_section}.")

    # === Traitement des demi-droites, on creer notre liste de demidroite===
    demi_droites = creer_demi_droites(poutres_decoupees)
    
# Application de la logique principale sur les deux poutres section
    appliquer_grand_tableau_aux_sections(
        demi_droites, poutres_decoupees, index_gauche, index_droite
    )

 # Application des règles simples sur les autres segments
    for i, demi in enumerate(demi_droites):
        if i != index_gauche and i != index_droite:
            appliquer_regles_simples(demi, poutres_decoupees[i])
            
# Et on fini par la propagation pour determiner toute les equations
    demi_droites = propagation_equations(demi_droites)

    return demi_droites

