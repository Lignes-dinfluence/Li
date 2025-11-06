# enveloppe_tranchant.py

def evaluer_LI(demi_droites, x):
    """
    Évalue la ligne d'influence à l'abscisse x.
    Cherche la demi-droite qui contient x.
    """
    for d in demi_droites:
        if d.x_start - 1e-9 <= x <= d.x_end + 1e-9:
            if d.eq_known and d.eq is not None:
                return d.eq(x)
            else:
                return 0.0
    return 0.0

def calcul_enveloppe_tranchant(demi_droites, n_points=200):
    """
    Calcule l'enveloppe max et min de l'effort tranchant
    pour une charge ponctuelle mobile.
    Renvoie xs, enveloppe_max, enveloppe_min (listes de float).
    """
    x_start = min(d.x_start for d in demi_droites)
    x_end   = max(d.x_end for d in demi_droites)
    xs = [x_start + i * (x_end - x_start) / (n_points - 1) for i in range(n_points)]
    enveloppe_max = []
    enveloppe_min = []
    for xi in xs:
        valeurs = []
        # On fait circuler la charge sur toute la structure :
        # Ici, la L.I. est justement l'effort tranchant en xi quand la charge est à xi
        # Donc il suffit d'évaluer la L.I. à xi
        v = evaluer_LI(demi_droites, xi)
        enveloppe_max.append(max(0, v))
        enveloppe_min.append(min(0, v))
    return xs, enveloppe_max, enveloppe_min
