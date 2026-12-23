
from pathlib import Path
import subprocess


class KZExecutor:

    def __init__(self):
        self.desktop = (Path.home() / "Desktop").resolve()

    def get_path(self, value):

        if not isinstance(value, str) or not value.strip():
            raise ValueError("Dosya yolu boş.")

        path = Path(value).expanduser()

        if not path.is_absolute():
            path = self.desktop / path

        path = path.resolve()

        if not path.is_relative_to(self.desktop):
            raise ValueError("Masaüstü dışına erişilemez.")

        return path

    def create_folder(self, parameters):

        target = self.get_path(parameters.get("name"))

        target.mkdir(parents=True, exist_ok=True)

        return f"Klasör hazır: {target}"

    def create_file(self, parameters):

        target = self.get_path(parameters.get("name"))

        target.parent.mkdir(parents=True, exist_ok=True)

        if target.exists():
            if not target.is_file():
                raise ValueError("Hedef bir dosya değil.")

            return f"Dosya zaten mevcut: {target}"

        target.touch()

        return f"Dosya oluşturuldu: {target}"

    def write_file(self, parameters):

        target = self.get_path(parameters.get("name"))
        content = parameters.get("content")

        if not isinstance(content, str) or not content.strip():
            raise ValueError("Dosya içeriği boş.")

        if not target.is_file():
            raise FileNotFoundError("Dosya bulunamadı.")

        if target.stat().st_size != 0:
            raise FileExistsError(
                "Dosya boş değil. Mevcut içerik korunuyor."
            )

        target.write_text(content, encoding="utf-8")

        return f"Dosyaya yazıldı: {target}"

    def move_file(self, parameters):

        source = self.get_path(parameters.get("source"))
        destination = self.get_path(parameters.get("destination"))

        if not source.is_file():
            raise FileNotFoundError("Kaynak dosya bulunamadı.")

        if destination.exists():
            raise FileExistsError("Hedef zaten mevcut.")

        destination.parent.mkdir(parents=True, exist_ok=True)
        source.rename(destination)

        return f"Dosya taşındı: {destination}"

    def open_program(self, parameters):

        allowed_programs = {
            "notepad": "notepad.exe",
            "calculator": "calc.exe",
            "paint": "mspaint.exe"
        }

        name = parameters.get("name", "").lower()

        if name not in allowed_programs:
            raise ValueError("Desteklenmeyen program.")

        subprocess.Popen([allowed_programs[name]])

        return f"Program açıldı: {name}"

    def execute(self, plan):

        if not isinstance(plan, dict):
            return "Geçersiz görev planı."

        steps = plan.get("steps", [])

        if not isinstance(steps, list) or not steps:
            return "Uygulanabilir görev bulunamadı."

        if len(steps) > 15:
            return "En fazla 15 işlem yapılabilir."

        actions = {
            "create_folder": self.create_folder,
            "create_file": self.create_file,
            "write_file": self.write_file,
            "move_file": self.move_file,
            "open_program": self.open_program
        }

        results = []

        for index, step in enumerate(steps, start=1):

            try:
                action = step.get("action")
                parameters = step.get("parameters", {})

                function = actions.get(action)

                if function is None:
                    raise ValueError(
                        f"Desteklenmeyen işlem: {action}"
                    )

                result = function(parameters)

                results.append(f"[{index}] BAŞARILI: {result}")

            except Exception as error:

                results.append(f"[{index}] HATA: {error}")
                results.append("Sonraki işlemler durduruldu.")
                break

        return "\n".join(results)
