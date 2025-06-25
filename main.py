from calcul.structure_de_base import Poutre
from calcul.decoupe_la_structure_moment import decouper_poutres

poutres = [
    Poutre(0, 5, appuis=[{'x': 2, 'type': 'simple'}, {'x': 4, 'type': 'double'}]),
    Poutre(5, 10, appuis=[{'x': 7, 'type': 'simple'}])
]

abscisse_de_la_section = 3
poutres = decouper_poutres(poutres, abscisse_de_la_section)

for p in poutres:
    print(p)
