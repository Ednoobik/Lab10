import json, requests, random, webbrowser
import pyttsx3, pyaudio, vosk
from PIL import Image
from io import BytesIO


def say(text):
    print(f"Ассистент: {text}")
    try:
        engine = pyttsx3.init()
        engine.setProperty('rate', 180)
        engine.say(text)
        engine.runAndWait()
        engine.stop()
    except Exception as e:
        print(f"Ошибка озвучки: {e}")

class Recognize:
    def __init__(self):
        self.model = vosk.Model('model_small')
        self.record = vosk.KaldiRecognizer(self.model, 16000)
        self.pa = pyaudio.PyAudio()
        self.stream = self.pa.open(format=pyaudio.paInt16, channels=1, rate=16000, 
                                 input=True, frames_per_buffer=8000)

def manage_assistant():
    try:
        rec = Recognize()
    except Exception as e:
        print(f"Не удалось запустить микрофон: {e}")
        return

    say("Ассистент Рика и Морти готов")
    char_data = None

    while True:
        data = rec.stream.read(8000, exception_on_overflow=False)
        if rec.record.AcceptWaveform(data) and len(data) > 0:
            answer = json.loads(rec.record.Result())
            text = answer['text']
            
            if not text:
                continue
                
            print(f"Вы сказали: {text}")

            # 1. СЛУЧАЙНЫЙ
            if "случайный" in text or "персонаж" in text:
                rec.stream.stop_stream()
                try:
                    char_id = random.randint(1, 826)
                    r = requests.get(f"https://rickandmortyapi.com/api/character/{char_id}", timeout=5)
                    char_data = r.json()
                    say(f"Нашла персонажа: {char_data['name']}")
                except:
                    say("Проблема с доступом к сети")
                rec.stream.start_stream()

            # 2. ЭПИЗОД
            elif "эпизод" in text:
                rec.stream.stop_stream()
                if char_data:
                    ep_num = char_data['episode'][0].split('/')[-1]
                    say(f"Первое появление в эпизоде номер {ep_num}")
                else:
                    say("Сначала выберите случайного персонажа")
                rec.stream.start_stream()

            # 3. ПОКАЗАТЬ
            elif "показать" in text or "открой" in text:
                if char_data:
                    webbrowser.open(char_data['image'])
                    print("Картинка открыта в браузере")
                else:
                    rec.stream.stop_stream()
                    say("Персонаж не выбран")
                    rec.stream.start_stream()

            # 4. РАЗРЕШЕНИЕ
            elif "разрешение" in text or "размер" in text:
                rec.stream.stop_stream()
                if char_data:
                    try:
                        r = requests.get(char_data['image'])
                        img = Image.open(BytesIO(r.content))
                        say(f"Разрешение картинки {img.size[0]} на {img.size[1]} пикселей")
                    except:
                        say("Не удалось загрузить изображение")
                else:
                    say("Данные отсутствуют")
                rec.stream.start_stream()

            # 5. СОХРАНИТЬ
            elif "сохранить" in text:
                rec.stream.stop_stream()
                if char_data:
                    try:
                        img_data = requests.get(char_data['image']).content
                        filename = f"{char_data['name']}.jpg".replace(" ", "_")
                        with open(filename, 'wb') as f:
                            f.write(img_data)
                        say(f"Сохранила файл под именем {filename}")
                    except:
                        say("Ошибка при сохранении")
                else:
                    say("Нечего сохранять")
                rec.stream.start_stream()

            # ВЫХОД
            elif "стоп" in text or "закрыть" in text:
                rec.stream.stop_stream()
                say("До связи, удачи в приключениях")
                break

            # ОБРАБОТКА ОШИБКИ
            else:
                say("Ошибка в запросе: команда не распознана.")

if __name__ == "__main__":
    manage_assistant()