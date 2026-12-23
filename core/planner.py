
import json
import requests

import config
from core.brain import KZBrain


class KZPlanner:

    ALLOWED_ACTIONS = {
        "create_folder": {"name"},
        "create_file": {"name"},
        "write_file": {"name", "content"},
        "move_file": {"source", "destination"},
        "open_program": {"name"},
    }

    ALLOWED_PROGRAMS = {
        "notepad",
        "calculator",
        "paint",
    }

    def __init__(self):
        self.brain = KZBrain()

    def extract_json(self, response):

        if not isinstance(response, str):
            raise ValueError("AI cevabı metin değil.")

        response = response.strip()

        if response.startswith("Yerel AI hatası:"):
            raise ValueError(response)

        if response.startswith("Bulut AI kullanılamıyor."):
            raise ValueError(response)

        try:
            result = json.loads(response)
            if isinstance(result, dict):
                return result
        except json.JSONDecodeError:
            pass

        raise ValueError(
            "AI cevabı eksik veya geçersiz JSON. "
            "Cevabın son kısmı: " + response[-500:]
        )

    def validate_text(self, value, field_name, max_length=500):

        if not isinstance(value, str):
            raise ValueError(f"{field_name} metin olmalı.")

        if not value.strip():
            raise ValueError(f"{field_name} boş olamaz.")

        if len(value) > max_length:
            raise ValueError(f"{field_name} çok uzun.")

    def validate_plan(self, plan, task):

        if not isinstance(plan, dict):
            raise ValueError("Plan geçersiz.")

        goal = plan.get("goal", task)
        self.validate_text(goal, "goal")

        steps = plan.get("steps")

        if not isinstance(steps, list) or not steps:
            raise ValueError("Plan adımları geçersiz.")

        if len(steps) > config.MAX_TASK_STEPS:
            raise ValueError("İşlem sayısı sınırı aşıldı.")

        validated_steps = []

        for index, step in enumerate(steps, start=1):

            if not isinstance(step, dict):
                raise ValueError(f"{index}. adım geçersiz.")

            action = step.get("action")
            parameters = step.get("parameters")

            if action not in self.ALLOWED_ACTIONS:
                raise ValueError(
                    f"Desteklenmeyen işlem: {action}"
                )

            if not isinstance(parameters, dict):
                raise ValueError(
                    f"{index}. adımın parametreleri geçersiz."
                )

            expected = self.ALLOWED_ACTIONS[action]

            missing = expected - set(parameters.keys())
            extra = set(parameters.keys()) - expected

            if missing:
                raise ValueError(
                    f"{index}. adımda eksik parametre: {missing}"
                )

            if extra:
                raise ValueError(
                    f"{index}. adımda beklenmeyen parametre: {extra}"
                )

            clean_parameters = {}

            for key, value in parameters.items():

                if key == "content":
                    self.validate_text(
                        value,
                        "Dosya içeriği",
                        50000
                    )
                else:
                    self.validate_text(
                        value,
                        key,
                        500
                    )

                clean_parameters[key] = value

            if action == "open_program":
                if clean_parameters["name"].lower() not in self.ALLOWED_PROGRAMS:
                    raise ValueError("İzin verilmeyen program.")

            validated_steps.append({
                "action": action,
                "parameters": clean_parameters
            })

        return {
            "goal": goal,
            "steps": validated_steps
        }

    def build_prompt(self, task):

        return f"""
Sen KZ_AGENT'in görev planlayıcısısın.

KULLANICI İSTEĞİ:
{task}

YALNIZCA gerekli işlemleri planla.

İZİNLİ İŞLEMLER:

create_folder:
{{"name": "klasör yolu"}}

create_file:
{{"name": "dosya yolu"}}

write_file:
{{"name": "dosya yolu", "content": "içerik"}}

move_file:
{{"source": "kaynak", "destination": "hedef"}}

open_program:
{{"name": "notepad"}}

İzin verilen programlar:
notepad, calculator, paint

KURALLAR:
1. Kullanıcının istemediği dosyaları oluşturma.
2. Kullanıcının istemediği programları açma.
3. Sadece görev için zorunlu işlemleri ekle.
4. Dosya oluşturulmadan önce klasörünü oluştur.
5. Dosya içeriğini eksiksiz üret.
6. Var olan dosyaların üzerine yazma.
7. Dosya silme işlemi üretme.
8. Terminal komutu üretme.
9. En fazla {config.MAX_TASK_STEPS} adım oluştur.
10. Her adımda action ve parameters alanları zorunludur.
11. JSON dışında hiçbir açıklama yazma.
12. JSON'u mutlaka eksiksiz kapat.

ÖRNEK:
{{
    "goal": "Python dosyası oluşturmak",
    "steps": [
        {{
            "action": "create_folder",
            "parameters": {{
                "name": "KZ_TEST"
            }}
        }},
        {{
            "action": "create_file",
            "parameters": {{
                "name": "KZ_TEST/main.py"
            }}
        }},
        {{
            "action": "write_file",
            "parameters": {{
                "name": "KZ_TEST/main.py",
                "content": "print('Hello from KZ_AGENT!')"
            }}
        }}
    ]
}}
"""

    def create_plan(self, task):

        prompt = self.build_prompt(task)

        for attempt in range(2):

            response = self.brain.ask(prompt)

            try:
                plan = self.extract_json(response)
                return self.validate_plan(plan, task)

            except Exception as error:

                if attempt == 0:
                    prompt += """

ÖNCEKİ CEVABIN GEÇERSİZ JSON OLDU.
Bu defa daha kısa ve eksiksiz bir JSON üret.
Sadece kullanıcının istediği işlemleri ekle.
JSON dışında hiçbir şey yazma.
"""
                    continue

                return {
                    "goal": task,
                    "steps": [],
                    "error": str(error)
                }
