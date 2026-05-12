import pyttsx3
engine = pyttsx3.init()
print("Доступные голоса:")
for voice in engine.getProperty('voices'):
    print(f"- {voice.name} (ID: {voice.id})")

engine.say("Привет! Если ты меня слышишь, значит библиотека работает.")
engine.runAndWait()