
import json

from core.brain import KZBrain
from core.vision import KZVision
from computer.screen import KZScreen
from computer.mouse import KZMouse
from computer.keyboard import KZKeyboard


class KZAgent:

    def __init__(self):
        self.brain = KZBrain()
        self.vision = KZVision()
        self.screen = KZScreen()
        self.mouse = KZMouse()
        self.keyboard = KZKeyboard()

        self.max_steps = 8
        self.completed_texts = set()

    def get_next_action(self, task, screen_description):

        prompt = f"""
Sen KZ_AGENT isimli bilgisayar asistanının karar sistemisin.

Kullanıcının görevi:
{task}

Ekran analizi:
{screen_description}

Daha önce yazılmış metinler:
{list(self.completed_texts)}

Sadece bir sonraki işlemi belirle.

İzin verilen işlemler:

1. click
Parametreler: x, y

2. move_mouse
Parametreler: x, y

3. type_text
Parametre: text

4. press
Parametre: key

5. scroll
Parametre: amount

6. done
Parametre yok.

İzin verilen tuşlar:
enter, tab, esc, space, backspace,
up, down, left, right, home, end

Kurallar:
- Kullanıcının görevinden sapma.
- Aynı metni tekrar tekrar yazma.
- Daha önce tamamlanan bir işlemi gereksiz yere tekrarlama.
- Ekranda görmediğin öğeleri uydurma.
- Görev tamamlandıysa done kullan.
- Görev tamamlanmadıysa tahmin yürütme.
- Dosya silme veya sistem ayarlarını değiştirme.
- Komut satırında komut çalıştırma.

SADECE geçerli JSON döndür.

Örnek:
{{
    "action": "type_text",
    "parameters": {{
        "text": "Hello from KZ_AGENT!"
    }},
    "reason": "Metin alanına yazı yazılması gerekiyor."
}}
"""

        response = self.brain.ask(prompt)

        try:
            start = response.find("{")
            end = response.rfind("}") + 1

            if start == -1 or end <= start:
                raise ValueError("JSON bulunamadı.")

            result = json.loads(response[start:end])

            if not isinstance(result, dict):
                raise ValueError("Geçersiz işlem.")

            allowed = {
                "click",
                "move_mouse",
                "type_text",
                "press",
                "scroll",
                "done"
            }

            if result.get("action") not in allowed:
                raise ValueError("İzin verilmeyen işlem.")

            if not isinstance(result.get("parameters", {}), dict):
                raise ValueError("Geçersiz parametreler.")

            return result

        except Exception as error:
            raise RuntimeError(f"Plan oluşturulamadı: {error}")

    def execute_action(self, action):

        name = action.get("action")
        parameters = action.get("parameters", {})

        if name == "done":
            return "Görev tamamlandı."

        if name == "click":
            x = parameters.get("x")
            y = parameters.get("y")

            self.mouse.validate_coordinates(x, y)

            return self.mouse.click(x, y)

        if name == "move_mouse":
            return self.mouse.move_to(
                parameters.get("x"),
                parameters.get("y")
            )

        if name == "type_text":
            text = parameters.get("text")

            if not isinstance(text, str):
                raise ValueError("Metin geçersiz.")

            if len(text) > 200:
                raise ValueError("Metin çok uzun.")

            result = self.keyboard.type_text(text)

            self.completed_texts.add(text)

            return result

        if name == "press":
            return self.keyboard.press(
                parameters.get("key", "")
            )

        if name == "scroll":
            return self.mouse.scroll(
                parameters.get("amount")
            )

        raise ValueError("Bilinmeyen işlem.")

    def run(self, task):

        if not isinstance(task, str) or not task.strip():
            print("Görev boş olamaz.")
            return

        print("\nKZ_AGENT görevi başlatıyor...")
        print("Görev:", task)

        for step in range(1, self.max_steps + 1):

            print(f"\n--- ADIM {step}/{self.max_steps} ---")

            try:
                image = self.screen.capture_screen()

                screen_description = self.vision.analyze(
                    image,
                    question=(
                        "Bu bilgisayar ekranını incele. "
                        "Görünen uygulamaları ve metin alanlarını "
                        "Türkçe olarak açıkla. "
                        "Görevle ilgili öğelere odaklan. "
                        "Görmediğin şeyleri uydurma."
                    )
                )

                if screen_description.startswith("HATA:"):
                    print(screen_description)
                    break

                print("\nEKRAN ANALİZİ:")
                print(screen_description)

                action = self.get_next_action(
                    task,
                    screen_description
                )

                name = action["action"]
                parameters = action.get("parameters", {})
                reason = action.get(
                    "reason",
                    "Açıklama verilmedi."
                )

                if name == "done":
                    print("\nKZ_AGENT: Görev tamamlandı.")
                    break

                print("\nÖNERİLEN İŞLEM:")
                print("İşlem:", name)
                print("Parametreler:", parameters)
                print("Neden:", reason)

                answer = input(
                    "\nİşlem onaylansın mı? (y/n/s): "
                ).strip().lower()

                if answer == "s":
                    print("KZ_AGENT durduruldu.")
                    break

                if answer == "n":
                    print("İşlem reddedildi.")
                    continue

                if answer != "y":
                    print("Geçersiz seçim. İşlem yapılmadı.")
                    continue

                result = self.execute_action(action)

                print("SONUÇ:", result)

            except KeyboardInterrupt:
                print("\nKZ_AGENT kullanıcı tarafından durduruldu.")
                break

            except Exception as error:
                print("HATA:", error)
                print("Güvenlik nedeniyle görev durduruldu.")
                break

        else:
            print("\nMaksimum işlem sayısına ulaşıldı.")

        print("\nKZ_AGENT oturumu sona erdi.")
