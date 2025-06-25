def calcul_effet(section, effet):
    if effet == "moment":
        resultat = section * 10
    elif effet == "effort_tranchant":
        resultat = section * 2
    else:
        resultat = 0
    return resultat

def demander_section_et_effet():
    try:
        section = float(input("À quelle abscisse se trouve la section à étudier ? "))
    except ValueError:
        print("Merci d'entrer un nombre !")
        return demander_section_et_effet()

    print("Quel effet voulez-vous étudier ?")
    print("1 : moment\n2 : effort_tranchant")
    choix = input("Votre choix : ")
    if choix == "1":
        effet = "moment"
    elif choix == "2":
        effet = "effort_tranchant"
    else:
        print("Choix non valide, on recommence.")
        return demander_section_et_effet()
    return section, effet

# Partie principale
section, effet = demander_section_et_effet()
resultat = calcul_effet(section, effet)
print(f"Résultat pour la section à {section} et effet '{effet}' : {resultat}")
