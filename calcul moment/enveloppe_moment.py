def calcul_enveloppe_moment_globale(poutres, n_sections=200):
    """
    Calcule l'enveloppe max/min du moment fléchissant pour toute la poutre,
    sans exclure aucun point.
    Renvoie xs, enveloppe_max, enveloppe_min
    """
    from decoupe_la_structure_moment import decouper_poutres
    from verification_moment import verifier_et_synchroniser_moment
    from demi_droite_moment import traiter_demi_droites_apres_decoupe
    from structure_de_base import Poutre

    x_start = min(p.abscisse_depart for p in poutres)
    x_end   = max(p.abscisse_arrivee for p in poutres)
    xs = [x_start + i*(x_end-x_start)/(n_sections-1) for i in range(n_sections)]
    enveloppe_max = []
    enveloppe_min = []

    for x_section in xs:
        poutres_decoupees = decouper_poutres(
            [Poutre(p.abscisse_depart, p.abscisse_arrivee, list(p.appuis)) for p in poutres],
            x_section
        )
        verifier_et_synchroniser_moment(poutres_decoupees)
        demi_droites = traiter_demi_droites_apres_decoupe(poutres_decoupees, x_section)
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
