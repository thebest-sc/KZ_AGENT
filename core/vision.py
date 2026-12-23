
import base64
import io
import requests

from PIL import Image


class KZVision:

    def __init__(self):
        self.api_url = "http://localhost:11434/api/chat"
        self.model = "qwen2.5vl:3b"
        self.timeout = (10, 300)
        self.max_image_size = (1280, 800)

    def prepare_image(self, image):

        if isinstance(image, str):
            image = Image.open(image)

        if not isinstance(image, Image.Image):
            raise ValueError("Geçersiz görüntü.")

        image = image.convert("RGB")
        image.thumbnail(self.max_image_size)

        buffer = io.BytesIO()

        image.save(
            buffer,
            format="JPEG",
            quality=80,
            optimize=True
        )

        return base64.b64encode(
            buffer.getvalue()
        ).decode("utf-8")

    def analyze(self, image, question=None):

        try:
            print("KZ_VISION: Görüntü hazırlanıyor...")

            image_data = self.prepare_image(image)

            if question is None:
                question = (
                    "Bu bir bilgisayar ekran görüntüsüdür. "
                    "Ekranda gördüğün önemli öğeleri Türkçe olarak "
                    "en fazla 5 kısa maddeyle açıkla. "
                    "Görmediğin şeyleri tahmin etme. "
                    "Tekrarlanan ifadeler kullanma. "
                    "Sadece açıklamayı yaz."
                )

            print("KZ_VISION: Ollama modeline gönderiliyor...")

            response = requests.post(
                self.api_url,
                json={
                    "model": self.model,
                    "messages": [
                        {
                            "role": "user",
                            "content": question,
                            "images": [image_data]
                        }
                    ],
                    "stream": False,
                    "keep_alive": "5m",
                    "options": {
                        "temperature": 0.1,
                        "num_predict": 120,
                        "repeat_penalty": 1.2,
                        "repeat_last_n": 64,
                        "top_k": 20,
                        "top_p": 0.8
                    }
                },
                timeout=self.timeout
            )

            response.raise_for_status()

            result = response.json()

            content = result.get(
                "message", {}
            ).get("content", "")

            if not content.strip():
                return "HATA: AI boş cevap döndürdü."

            print("KZ_VISION: Analiz tamamlandı.")

            return content.strip()

        except requests.exceptions.Timeout:
            return "HATA: Görüntü analizi zaman aşımına uğradı."

        except requests.exceptions.ConnectionError:
            return "HATA: Ollama çalışmıyor."

        except requests.exceptions.HTTPError as error:
            return f"HATA: Ollama HTTP hatası: {error}"

        except Exception as error:
            return f"HATA: {type(error).__name__}: {error}"
