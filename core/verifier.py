
from pathlib import Path
import subprocess


class KZVerifier:

    def __init__(self):
        self.desktop = (Path.home() / "Desktop").resolve()

    def get_path(self, value):

        if not isinstance(value, str) or not value.strip():
            raise ValueError("Kontrol edilecek dosya yolu geçersiz.")

        path = Path(value).expanduser()

        if not path.is_absolute():
            path = self.desktop / path

        path = path.resolve()

        if not path.is_relative_to(self.desktop):
            raise ValueError("Masaüstü dışındaki yollar kontrol edilemez.")

        return path

    def verify_create_folder(self, parameters):

        path = self.get_path(parameters.get("name"))

        if path.exists() and path.is_dir():
            return {
                "success": True,
                "message": f"Klasör doğrulandı: {path}"
            }

        return {
            "success": False,
            "message": "Oluşturulması istenen klasör bulunamadı."
        }

    def verify_create_file(self, parameters):

        path = self.get_path(parameters.get("name"))

        if path.exists() and path.is_file():
            return {
                "success": True,
                "message": f"Dosya doğrulandı: {path}"
            }

        return {
            "success": False,
            "message": "Oluşturulması istenen dosya bulunamadı."
        }

    def verify_write_file(self, parameters):

        path = self.get_path(parameters.get("name"))
        expected = parameters.get("content")

        if not path.is_file():
            return {
                "success": False,
                "message": "Yazılması istenen dosya bulunamadı."
            }

        if not isinstance(expected, str):
            return {
                "success": False,
                "message": "Beklenen içerik geçersiz."
            }

        actual = path.read_text(encoding="utf-8")

        if actual == expected:
            return {
                "success": True,
                "message": "Dosya içeriği doğrulandı."
            }

        return {
            "success": False,
            "message": "Dosya içeriği beklenen içerikle eşleşmiyor."
        }

    def verify_move_file(self, parameters):

        source = self.get_path(parameters.get("source"))
        destination = self.get_path(parameters.get("destination"))

        if destination.is_file() and not source.exists():
            return {
                "success": True,
                "message": "Dosyanın taşındığı doğrulandı."
            }

        return {
            "success": False,
            "message": "Dosyanın taşınması doğrulanamadı."
        }

    def verify_open_program(self, parameters):

        programs = {
            "notepad": "notepad.exe",
            "calculator": "calc.exe",
            "paint": "mspaint.exe"
        }

        name = parameters.get("name", "").lower()

        if name not in programs:
            return {
                "success": False,
                "message": "Desteklenmeyen program."
            }

        try:
            result = subprocess.run(
                [
                    "tasklist",
                    "/FI",
                    f"IMAGENAME eq {programs[name]}"
                ],
                capture_output=True,
                text=True,
                timeout=5,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)
            )

            running = programs[name].lower() in result.stdout.lower()

            return {
                "success": running,
                "message": (
                    "Program süreci bulundu."
                    if running
                    else "Program süreci bulunamadı."
                )
            }

        except Exception as error:

            return {
                "success": False,
                "message": f"Program kontrol hatası: {error}"
            }

    def verify(self, step):

        if not isinstance(step, dict):
            return {
                "success": False,
                "message": "Geçersiz görev adımı."
            }

        action = step.get("action")
        parameters = step.get("parameters", {})

        if not isinstance(parameters, dict):
            return {
                "success": False,
                "message": "İşlem parametreleri geçersiz."
            }

        verifiers = {
            "create_folder": self.verify_create_folder,
            "create_file": self.verify_create_file,
            "write_file": self.verify_write_file,
            "move_file": self.verify_move_file,
            "open_program": self.verify_open_program
        }

        verifier = verifiers.get(action)

        if verifier is None:
            return {
                "success": False,
                "message": f"Doğrulayıcı bulunamadı: {action}"
            }

        try:
            return verifier(parameters)

        except Exception as error:

            return {
                "success": False,
                "message": f"Doğrulama hatası: {error}"
            }
