def points_valides(xs, poutres):
    """Retourne la liste des abscisses xs qui tombent dans au moins une poutre (inclus extrémités).
    """
    xs_valides = []
    for x in xs:
        for poutre in poutres:
            # Si x est dans une poutre, on le garde
            if poutre.abscisse_depart - 1e-9 <= x <= poutre.abscisse_arrivee + 1e-9:
                xs_valides.append(x)
                break
    return xs_valides

def calcul_enveloppe_tranchant_globale(poutres, n_sections=200):
    """
    Calcule l'enveloppe max/min de l'effort tranchant pour toute la poutre,
    en excluant les points situés entre deux poutres.
    Renvoie xs_valides, enveloppe_max, enveloppe_min
    """
    from decoupe_provi import decouper_poutres_tranchant
    from verfi import verifier_et_synchroniser_tranchant
    from demi_droite_prvi import traiter_demi_droites_apres_decoupe
    from structure_de_base_ef import Poutre

    x_start = min(p.abscisse_depart for p in poutres)
    x_end   = max(p.abscisse_arrivee for p in poutres)
    xs_full = [x_start + i*(x_end-x_start)/(n_sections-1) for i in range(n_sections)]
    xs = points_valides(xs_full, poutres)   # <<< FILTRE ICI
    enveloppe_max = []
    enveloppe_min = []

    for x_section in xs:
        poutres_decoupees = decouper_poutres_tranchant(
            [Poutre(p.abscisse_depart, p.abscisse_arrivee, list(p.appuis)) for p in poutres],
            x_section
        )
        index_gauche, index_droite = verifier_et_synchroniser_tranchant(poutres_decoupees, x_section)
        demi_droites = traiter_demi_droites_apres_decoupe(
            poutres_decoupees, x_section, index_gauche, index_droite
        )
        LI = []
        for x_charge in xs:
            v = 0
            for d in demi_droites:
                if d.x_start - 1e-9 <= x_charge <= d.x_end + 1e-9 and d.eq_known and d.eq is not None:
                    v = d.eq(x_charge)
            LI.append(v)
        enveloppe_max.append(max(LI))
        enveloppe_min.append(min(LI))
    return xs, enveloppe_max, enveloppe_min
