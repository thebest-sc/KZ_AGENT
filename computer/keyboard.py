
import pyautogui


class KZKeyboard:

    def __init__(self):
        pyautogui.PAUSE = 0.1
        self.stopped = False

        self.allowed_keys = {
            "enter", "tab", "esc", "space",
            "backspace", "delete",
            "up", "down", "left", "right",
            "home", "end", "pageup", "pagedown"
        }

        self.allowed_hotkeys = {
            ("ctrl", "a"),
            ("ctrl", "c"),
            ("ctrl", "v"),
            ("ctrl", "x"),
            ("ctrl", "z"),
            ("ctrl", "y"),
            ("ctrl", "f"),
            ("ctrl", "n"),
            ("ctrl", "o"),
            ("ctrl", "p"),
            ("shift", "tab")
        }

    def type_text(self, text, interval=0.02):
        """Metin yazar."""

        if self.stopped:
            return "HATA: Klavye kontrolü durduruldu."

        if not isinstance(text, str):
            raise ValueError("Yazılacak içerik metin olmalı.")

        if len(text) > 2000:
            raise ValueError("Tek seferde en fazla 2000 karakter yazılabilir.")

        if not isinstance(interval, (int, float)):
            raise ValueError("Yazma aralığı sayısal olmalı.")

        if not 0 <= interval <= 1:
            raise ValueError("Yazma aralığı 0-1 saniye olmalı.")

        pyautogui.write(text, interval=interval)

        return f"{len(text)} karakter yazıldı."

    def press(self, key):
        """İzin verilen tek bir tuşa basar."""

        if self.stopped:
            return "HATA: Klavye kontrolü durduruldu."

        key = key.lower()

        if key not in self.allowed_keys:
            raise ValueError(f"İzin verilmeyen tuş: {key}")

        pyautogui.press(key)

        return f"Tuşa basıldı: {key}"

    def hotkey(self, *keys):
        """İzin verilen klavye kısayollarını çalıştırır."""

        if self.stopped:
            return "HATA: Klavye kontrolü durduruldu."

        normalized = tuple(key.lower() for key in keys)

        if normalized not in self.allowed_hotkeys:
            raise ValueError("Bu klavye kısayoluna izin verilmiyor.")

        pyautogui.hotkey(*normalized)

        return f"Kısayol çalıştırıldı: {' + '.join(normalized)}"

    def stop(self):
        """Klavye işlemlerini durdurur."""

        self.stopped = True

        return "Klavye kontrolü durduruldu."

    def resume(self):
        """Klavye kontrolünü yeniden etkinleştirir."""

        self.stopped = False

        return "Klavye kontrolü yeniden etkinleştirildi."
