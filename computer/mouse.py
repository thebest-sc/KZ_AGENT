
import pyautogui


class KZMouse:

    def __init__(self):
        self.screen_width, self.screen_height = pyautogui.size()

        # Fare ekranın sol üst köşesine götürülürse
        # PyAutoGUI acil durdurma hatası verir.
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.1

        self.stopped = False

    def get_position(self):
        """Farenin mevcut konumunu öğrenir."""

        position = pyautogui.position()

        return {
            "x": position.x,
            "y": position.y
        }

    def validate_coordinates(self, x, y):
        """Koordinatların ekran sınırlarında olduğunu kontrol eder."""

        if not isinstance(x, int) or not isinstance(y, int):
            raise ValueError("Koordinatlar tam sayı olmalı.")

        if not (0 <= x < self.screen_width):
            raise ValueError("X koordinatı ekran dışında.")

        if not (0 <= y < self.screen_height):
            raise ValueError("Y koordinatı ekran dışında.")

    def move_to(self, x, y, duration=0.3):
        """Fareyi belirtilen konuma götürür."""

        if self.stopped:
            return "HATA: Fare kontrolü durduruldu."

        self.validate_coordinates(x, y)

        if not isinstance(duration, (int, float)):
            raise ValueError("Süre sayısal olmalı.")

        if not 0 <= duration <= 5:
            raise ValueError("Hareket süresi 0-5 saniye olmalı.")

        pyautogui.moveTo(
            x,
            y,
            duration=duration
        )

        return f"Fare taşındı: ({x}, {y})"

    def click(self, x=None, y=None, button="left"):
        """Sol, sağ veya orta tıklama yapar."""

        if self.stopped:
            return "HATA: Fare kontrolü durduruldu."

        if button not in ("left", "right", "middle"):
            raise ValueError("Geçersiz fare tuşu.")

        if x is not None and y is not None:
            self.validate_coordinates(x, y)

            pyautogui.click(
                x=x,
                y=y,
                button=button
            )
        elif x is None and y is None:
            pyautogui.click(button=button)
        else:
            raise ValueError("X ve Y birlikte belirtilmeli.")

        return f"{button} tıklama yapıldı."

    def double_click(self, x=None, y=None):
        """Çift tıklama yapar."""

        if self.stopped:
            return "HATA: Fare kontrolü durduruldu."

        if x is not None and y is not None:
            self.validate_coordinates(x, y)
            pyautogui.doubleClick(x=x, y=y)

        elif x is None and y is None:
            pyautogui.doubleClick()

        else:
            raise ValueError("X ve Y birlikte belirtilmeli.")

        return "Çift tıklama yapıldı."

    def scroll(self, amount):
        """Fare tekerleğini kaydırır."""

        if self.stopped:
            return "HATA: Fare kontrolü durduruldu."

        if not isinstance(amount, int):
            raise ValueError("Kaydırma miktarı tam sayı olmalı.")

        if not -10 <= amount <= 10:
            raise ValueError("Kaydırma miktarı -10 ile 10 arasında olmalı.")

        pyautogui.scroll(amount)

        return f"Kaydırma yapıldı: {amount}"

    def stop(self):
        """Fare hareketlerini durdurur."""

        self.stopped = True
        pyautogui.mouseUp()

        return "Fare kontrolü durduruldu."

    def resume(self):
        """Fare kontrolünü tekrar etkinleştirir."""

        self.stopped = False

        return "Fare kontrolü yeniden etkinleştirildi."
