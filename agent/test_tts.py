from tts import parler, ecouter

parler("Y avait-il un couteau dans la cuisine ce matin ?")
reponse = ecouter()

if reponse:
    if "oui" in reponse.lower():
        parler("Très bien, je note qu'il y avait un couteau.")
    elif "non" in reponse.lower():
        parler("D'accord, il n'y avait pas de couteau.")
    else:
        parler("Je n'ai pas compris votre réponse.")