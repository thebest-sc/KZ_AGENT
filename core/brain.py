import requests
import config


class KZBrain:

    def __init__(self):
        self.mode = config.AI_MODE

    def ask_local(self, prompt):

        try:
            response = requests.post(
                config.OLLAMA_URL,
                json={
                    "model": config.OLLAMA_MODEL,
                    "messages": [
                        {
                            "role": "system",
                            "content": (
                                "You are KZ_AGENT, a computer assistant. "
                                "Respond in natural Turkish. "
                                "Never claim a task was completed unless "
                                "the execution system confirms it."
                            )
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    "stream": False
                },
                timeout=120
            )

            response.raise_for_status()

            return response.json()["message"]["content"]

        except Exception as error:
            return f"Yerel AI hatası: {error}"

    def ask_cloud(self, prompt):

        if not config.CLOUD_API_KEY:
            return None

        if not config.CLOUD_API_URL or not config.CLOUD_MODEL:
            return None

        try:
            response = requests.post(
                config.CLOUD_API_URL,
                headers={
                    "Authorization": (
                        f"Bearer {config.CLOUD_API_KEY}"
                    ),
                    "Content-Type": "application/json"
                },
                json={
                    "model": config.CLOUD_MODEL,
                    "messages": [
                        {
                            "role": "system",
                            "content": (
                                "You are KZ_AGENT. "
                                "Respond naturally in Turkish."
                            )
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                },
                timeout=120
            )

            response.raise_for_status()

            return response.json()["choices"][0]["message"]["content"]

        except Exception as error:
            print("Cloud AI error:", error)
            return None

    def ask(self, prompt):

        if self.mode == "local":
            return self.ask_local(prompt)

        if self.mode == "cloud":
            result = self.ask_cloud(prompt)
            return result or "Bulut AI kullanılamıyor."

        if self.mode == "hybrid":

            result = self.ask_local(prompt)

            if result.startswith("Yerel AI hatası:"):
                cloud_result = self.ask_cloud(prompt)

                if cloud_result:
                    return cloud_result

            return result

        return "Bilinmeyen AI modu."