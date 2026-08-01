import speech_recognition as sr
import pyttsx3

# Synthèse vocale (machine à humain) 
moteur_tts = pyttsx3.init()
moteur_tts.setProperty('rate', 170)

# Essayer de sélectionner une voix française si disponible
for voix in moteur_tts.getProperty('voices'):
    if 'fr' in voix.id.lower() or 'french' in voix.name.lower():
        moteur_tts.setProperty('voice', voix.id)
        break

def parler(texte):
    print(f"[Agent] {texte}")
    moteur_tts.say(texte)
    moteur_tts.runAndWait()


# Reconnaissance vocale (humain à machine)
recognizer = sr.Recognizer()

def ecouter():
    with sr.Microphone() as source:
        print("parlez maintenant...")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        audio = recognizer.listen(source)

    try:
        texte = recognizer.recognize_google(audio, language="fr-FR")
        print(f"[Vous avez dit] {texte}")
        return texte
    except sr.UnknownValueError:
        parler("Désolé, je n'ai pas compris.")
        return None
    except sr.RequestError:
        parler("Erreur de connexion au service de reconnaissance vocale.")
        return None